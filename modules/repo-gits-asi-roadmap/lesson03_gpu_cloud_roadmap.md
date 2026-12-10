# Phase 00 - Lesson 03: GPU Setup and Cloud

## Learning Objectives
- Verify local GPU with nvidia-smi and PyTorch CUDA API.
- Configure Google Colab Free T4 for cloud experiments.
- Benchmark 5000x5000 CPU/GPU matrix multiplication.
- Use warm-up and CUDA synchronization correctly.
- Estimate fp16 parameter capacity from VRAM.

## Problem Statement
Model training on a CPU can take hours. GPU acceleration provides orders-of-magnitude speedup for compatible workloads (matrix multiplication, dense tensor operations). GPU VRAM is bounded, so parameter capacity estimation is critical.

## Options (ordered)
1. Local NVIDIA GPU (if available) - nvidia-smi plus torch.cuda.is_available()
2. Google Colab Free T4 - zero cost, quota-dependent
3. Paid Cloud GPU (Lambda, RunPod, Vast.ai) - GOVERNANCE_BLOCKED_WITHOUT_L0_APPROVAL

## Local GT 730 - Prior Success (REPORTED_BY_L0)
NVIDIA GT 730 on NODE-01 (PC-i5) has previously demonstrated success in:
1. Python algorithm calculations (matrix operations, micro tensor math).
2. Running small open-source models via the Kanban-Fractal-Matryoshka (MRL) protocol.

**Explicit constraint**: GGUF full-model loading is NOT used on GT 730. Correct path: Python algorithm-layer micro compute (level-1 Matryoshka) followed by fractal-level model dispatch.

**Hardware caveat**: GT 730 has limited VRAM and older architecture. Specific variant/driver remain UNKNOWN until `nvidia-smi` is run.

## Detection: nvidia-smi vs PyTorch CUDA API
- nvidia-smi checks driver-level presence, works without PyTorch.
- torch.cuda.is_available() checks framework-level readiness.
- A GPU can be present (nvidia-smi works) but CUDA unavailable in PyTorch.
- Report each independently. Never conflate.

## VRAM fp16 Rules
- Theoretical parameters at fp16 = VRAM_BYTES / 2
- Practical weight-only = VRAM_BYTES * (1 - reserve_fraction) / 2
- Reserve covers activations, gradients, optimizer states during training.
- Do NOT claim theoretical equals training capacity.

## Benchmark Protocol
1. Warm-up run (not timed).
2. CPU lane: matmul(size x size) in float32, time.perf_counter().
3. GPU lane:
   - Move tensor to device using .to(cuda) (H2D transfer separate).
   - torch.cuda.synchronize() before start.
   - start = time.perf_counter().
   - result = torch.matmul(a, b).
   - torch.cuda.synchronize().
   - elapsed = time.perf_counter() - start.
4. Speedup = cpu_time / gpu_time (only when both times valid).

## Exercises
1. python gpu_check.py
2. python gpu_check.py --vram-gb 24 --reserve-fraction 0.20
3. python gpu_check.py --benchmark --size 2000
4. Colab T4: run gpu_check.py inside notebook, compare.

## Pre-Lesson Quiz
1. What is CUDA?
2. What is VRAM?

## Post-Lesson Quiz
1. Why is nvidia-smi not proof of PyTorch GPU readiness?
2. Why must CUDA be synchronized before timing?
3. What is the practical difference between theoretical and weight-only fp16 capacity?
4. Why is GGUF not used on GT 730, and what is used instead?

## Key Terms
CUDA, VRAM, fp16, Tensor Core, Warm-up, Synchronize, Matryoshka (MRL), Kanban-Fractal.

## WBS and Commissioning
- Phase A Compute Foundation (15%): hardware identity plus nvidia-smi
- Phase B Accelerator Intelligence (25%): CUDA probes plus CPU fallback
- Phase C VRAM Benchmark (20%): fp16 estimation plus warm-up benchmark
- Phase D Cloud Integration (25%): Colab Free T4 plus offload policy
- Phase E Commissioning (15%): acceptance record plus L0 approval

## Illustration Notice
The 48x speedup figure (8 hours CPU vs 10 minutes GPU) is CURRICULUM_ILLUSTRATION_NOT_LOCAL_EVIDENCE.