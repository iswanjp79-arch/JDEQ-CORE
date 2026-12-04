import timeit
import gc
import tracemalloc
import json
import ast
import importlib.util
import argparse
import pathlib
import sys

def benchmark_list_vs_generator(n=100000):
    def list_comp():
        return [i * 2 for i in range(n)]
    def gen_expr():
        return (i * 2 for i in range(n))
    
    t_list = timeit.timeit(list_comp, number=10)
    t_gen = timeit.timeit(gen_expr, number=10)
    return {"list_time": t_list, "generator_time": t_gen}

def demonstrate_memory_hygiene():
    tracemalloc.start()
    data = [i for i in range(1000000)]
    current, peak = tracemalloc.get_traced_memory()
    del data
    gc.collect()
    after, peak_after = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {"peak_before_mb": peak / 10**6, "current_after_mb": after / 10**6}

def inspect_notebook_file(ipynb_path):
    path = pathlib.Path(ipynb_path)
    if not path.exists() or path.suffix != '.ipynb':
        return {"error": "Invalid path or not an .ipynb file"}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            nb = json.load(f)
        cells = nb.get('cells', [])
        exec_counts = []
        for cell in cells:
            if cell.get('cell_type') == 'code':
                exec_counts.append(cell.get('execution_count'))
        
        warnings = []
        if None in exec_counts:
            warnings.append("Unrun cells detected (execution_count is null).")
        if exec_counts != sorted([c for c in exec_counts if c is not None]):
            warnings.append("Out-of-order execution detected.")
            
        return {
            "status": "INDICATIVE_ONLY",
            "message": "Static file inspection. Definitive verification requires Kernel > Restart & Run All.",
            "exec_counts": exec_counts,
            "warnings": warnings
        }
    except Exception as e:
        return {"error": str(e)}

def detect_optional_libraries():
    libs = ["numpy", "pandas", "matplotlib", "torch"]
    results = {}
    for lib in libs:
        if importlib.util.find_spec(lib) is not None:
            results[lib] = "AVAILABLE"
        else:
            results[lib] = "SKIPPED_OPTIONAL_LIB_NOT_INSTALLED"
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--inspect", type=str)
    args = parser.parse_args()
    
    if args.self_test:
        out = {
            "benchmark": benchmark_list_vs_generator(10000),
            "memory": demonstrate_memory_hygiene(),
            "libs": detect_optional_libraries()
        }
        print(json.dumps(out, indent=2))
    elif args.inspect:
        print(json.dumps(inspect_notebook_file(args.inspect), indent=2))
    else:
        parser.print_help()