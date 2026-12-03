#!/usr/bin/env python3
"""gpu_check.py - Read-only GPU/Cloud capability probe.
Standard library baseline. PyTorch import is optional.
No installation. No benchmark unless --benchmark is passed.
"""
import argparse
import json
import platform
import shutil
import subprocess
import sys
import time


def probe_nvidia_smi():
    exe = shutil.which("nvidia-smi")
    if not exe:
        return {"present": False, "path": None, "raw": None}
    try:
        result = subprocess.run(
            [exe, "--query-gpu=name,memory.total,driver_version",
             "--format=csv,noheader"],
            capture_output=True, text=True, timeout=10, shell=False
        )
        return {
            "present": True,
            "path": exe,
            "raw": result.stdout.strip() if result.returncode == 0 else result.stderr.strip()
        }
    except Exception as exc:
        return {"present": True, "path": exe, "raw": "ERROR: " + str(exc)}


def probe_torch():
    try:
        import torch
    except ImportError:
        return {"torch_present": False, "state": "SKIPPED_MISSING_TORCH"}
    except Exception as exc:
        return {"torch_present": False, "state": "IMPORT_ERROR: " + str(exc)}
    info = {
        "torch_present": True,
        "version": torch.__version__,
        "cuda_available": bool(torch.cuda.is_available()),
        "cuda_version": torch.version.cuda if hasattr(torch.version, "cuda") else None,
    }
    if info["cuda_available"]:
        try:
            info["device_name"] = torch.cuda.get_device_name(0)
            props = torch.cuda.get_device_properties(0)
            info["total_memory_bytes"] = props.total_memory
            info["total_memory_gb"] = round(props.total_memory / (1024 ** 3), 2)
        except Exception as exc:
            info["device_probe_error"] = str(exc)
    return info


def vram_fp16_calculator(vram_gb, reserve_fraction):
    vram_bytes = int(vram_gb * (1024 ** 3))
    theoretical = vram_bytes // 2
    practical = int(vram_bytes * (1.0 - reserve_fraction) // 2)
    return {
        "vram_gb": vram_gb,
        "reserve_fraction": reserve_fraction,
        "theoretical_parameters": theoretical,
        "practical_weight_only_parameters": practical,
        "classification": "WEIGHT_ONLY_ESTIMATE_NOT_TRAINING_CAPACITY"
    }


def benchmark_matmul(size):
    try:
        import torch
    except ImportError:
        return {"state": "SKIPPED_MISSING_TORCH"}
    result = {"state": "RUNNING", "size": size}
    cpu_dtype = torch.float32
    a_cpu = torch.randn(size, size, dtype=cpu_dtype)
    b_cpu = torch.randn(size, size, dtype=cpu_dtype)
    _ = torch.matmul(a_cpu, b_cpu)
    start = time.perf_counter()
    _ = torch.matmul(a_cpu, b_cpu)
    cpu_time = time.perf_counter() - start
    result["cpu_time_sec"] = round(cpu_time, 4)
    if not torch.cuda.is_available():
        result["gpu_state"] = "SKIPPED_NO_CUDA"
        return result
    try:
        a_gpu = a_cpu.to("cuda")
        b_gpu = b_cpu.to("cuda")
        _ = torch.matmul(a_gpu, b_gpu)
        torch.cuda.synchronize()
        start = time.perf_counter()
        _ = torch.matmul(a_gpu, b_gpu)
        torch.cuda.synchronize()
        gpu_time = time.perf_counter() - start
        result["gpu_time_sec"] = round(gpu_time, 4)
        result["gpu_state"] = "MEASURED"
        if gpu_time > 0:
            result["speedup_vs_cpu"] = round(cpu_time / gpu_time, 2)
        del a_gpu, b_gpu
        torch.cuda.empty_cache()
    except RuntimeError as exc:
        result["gpu_state"] = "ERROR: " + str(exc)
    return result


def build_report(args):
    smi = probe_nvidia_smi()
    report = {
        "platform": platform.platform(),
        "python_version": platform.python_version(),
        "epistemic_labels": {"nvidia_smi": "VERIFIED" if smi["present"] else "UNKNOWN"},
        "nvidia_smi": smi,
        "torch": probe_torch()
    }
    if args.vram_gb is not None:
        report["vram_calculator"] = vram_fp16_calculator(args.vram_gb, args.reserve_fraction)
    if args.benchmark:
        report["benchmark"] = benchmark_matmul(args.size)
    return report


def main():
    parser = argparse.ArgumentParser(
        description="Read-only GPU/Cloud capability probe (no installation).")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--vram-gb", type=float, default=None)
    parser.add_argument("--reserve-fraction", type=float, default=0.20)
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--size", type=int, default=5000)
    args = parser.parse_args()
    report = build_report(args)
    if args.json:
        print(json.dumps(report, indent=2, default=str))
        return
    print("=" * 60)
    print("GPU / CLOUD CAPABILITY REPORT")
    print("=" * 60)
    print("Platform        : " + report["platform"])
    print("Python          : " + report["python_version"])
    smi = report["nvidia_smi"]
    if smi["present"]:
        print("nvidia-smi      : FOUND at " + str(smi["path"]))
        if smi["raw"]:
            print("  raw           : " + str(smi["raw"]))
    else:
        print("nvidia-smi      : MISSING")
    tinfo = report["torch"]
    if tinfo.get("torch_present"):
        print("torch           : " + tinfo["version"])
        print("  CUDA available: " + str(tinfo["cuda_available"]))
        if tinfo.get("cuda_available"):
            print("  device        : " + str(tinfo.get("device_name", "N/A")))
            print("  VRAM          : " + str(tinfo.get("total_memory_gb", "N/A")) + " GB")
    else:
        print("torch           : " + tinfo["state"])
    if "vram_calculator" in report:
        vc = report["vram_calculator"]
        print("VRAM fp16 calc  : theoretical=" + format(vc["theoretical_parameters"], ","))
        print("  practical     : " + format(vc["practical_weight_only_parameters"], ",") + " (weight-only)")
    if "benchmark" in report:
        bm = report["benchmark"]
        print("Benchmark       : size=" + str(bm["size"]))
        print("  CPU time      : " + str(bm.get("cpu_time_sec", "N/A")) + " sec")
        print("  GPU state     : " + str(bm.get("gpu_state", "N/A")))
        if "gpu_time_sec" in bm:
            print("  GPU time      : " + str(bm["gpu_time_sec"]) + " sec")
        if "speedup_vs_cpu" in bm:
            print("  Speedup       : " + str(bm["speedup_vs_cpu"]) + "x")
    print("=" * 60)


if __name__ == "__main__":
    main()