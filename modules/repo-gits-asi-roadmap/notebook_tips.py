import json
import ast
import gc
import timeit
import tracemalloc
import importlib.util
import sys
from pathlib import Path
import argparse

def check_optional_libs():
    libs = ['numpy', 'pandas', 'matplotlib', 'torch']
    for lib in libs:
        if importlib.util.find_spec(lib) is None:
            print(f"SKIPPED_OPTIONAL_LIB_NOT_INSTALLED: {lib}")

def benchmark_example():
    code_to_test = """
a = [i for i in range(10000)]
sum(a)
"""
    execution_time = timeit.timeit(stmt=code_to_test, number=100)
    print(f"Benchmark Time: {execution_time:.4f} seconds")

def memory_cleanup_example():
    tracemalloc.start()
    big_data = [i for i in range(1000000)]
    current, peak = tracemalloc.get_traced_memory()
    print(f"Current memory: {current / 10**6} MB; Peak: {peak / 10**6} MB")
    del big_data
    gc.collect()
    tracemalloc.stop()
    print("Memory cleaned up.")

def parse_ipynb(filepath):
    # WARNING: Static analysis of .ipynb is indicative only and cannot prove loss of hidden kernel state without Kernel > Restart & Run All.
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            nb = json.load(f)
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return

    cells = nb.get('cells', [])
    last_exec = 0
    for i, cell in enumerate(cells):
        if cell.get('cell_type') == 'code':
            exec_count = cell.get('execution_count')
            source = ''.join(cell.get('source', []))
            try:
                ast.parse(source)
            except SyntaxError:
                print(f"WARNING: Syntax error in cell {i}")

            if exec_count is None:
                print(f"Cell {i}: Never executed (execution_count=None)")
            else:
                if exec_count <= last_exec and last_exec > 0:
                    print(f"WARNING: Out of order execution detected at cell {i}.")
                last_exec = exec_count

            outputs = cell.get('outputs', [])
            if outputs and exec_count is None:
                print(f"WARNING: Cell {i} has outputs but no execution_count. Stale state risk.")

def self_test():
    print("Running self-test...")
    check_optional_libs()
    benchmark_example()
    memory_cleanup_example()
    print("Self-test completed successfully.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Notebook Hygiene Tips")
    parser.add_argument("--self-test", action="store_true", help="Run self test")
    parser.add_argument("--file", type=str, help="Path to .ipynb file to analyze")
    args = parser.parse_args()

    if args.self_test:
        self_test()
    elif args.file:
        parse_ipynb(args.file)
    else:
        print("Provide --self-test or --file <path>")