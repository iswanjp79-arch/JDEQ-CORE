# PYTHON FOR AI ENGINEERING — LESSON SOP

**Document ID:** `MJD-TC-20261205-AG03-LESSON13-PYTHON-AI-ENG-098`  
**Version:** `1.0.0-proposal`  
**Status:** `PROPOSAL_PENDING_REVIEW`  
**Phase:** 00 — Setup & Tooling  
**Lesson:** 13 of 13 — Python for AI Engineering  
**Type:** Build  
**Languages:** Python, TypeScript (Python is the implementation target for this Task Card)  
**Duration:** approximately 120 minutes  
**Runtime baseline:** Python 3.11+; optional Python 3.12+ comparison  
**Authority:** L0  
**Planner:** AG-03  
**Executor:** AG-07  
**Independent audit:** AG-04 + AG-06  
**Governance:** DOLA AG-02  
**Execution mode:** `PLANNING_ONLY_ZERO_MUTATION`

---

## 1. Purpose and learning contract

The lessons that follow use a relatively small set of Python language and standard-library idioms. This lesson makes those idioms explicit before the learner has to read linear algebra, data pipelines, and model code. The emphasis is not on memorizing syntax. The learner must understand object identity, iterator lifetime, data contracts, reproducibility, numerical behavior, and the difference between Python-level loops and compiled array operations.

By the end of the lesson, the learner must be able to:

1. Read and write tuple unpacking, f-strings, comprehensions, type hints, dataclasses, closures, iterators, context managers, and the main guard.
2. Reproduce and repair three silent defects: shared mutable references, mutable function defaults, and exhausted generators reused across epochs.
3. Load and save canonical records through CSV and JSON using only the Python standard library.
4. Produce a repeatable train/test split from a private seeded random generator and stream mini-batches lazily.
5. Implement dot product, mean, population standard deviation, train-fitted standardization, and a nearest-centroid baseline.
6. Measure time and traced Python allocation memory, then explain why results differ by runtime and workload.
7. Explain the valid broadcasting rules and demonstrate the reason NumPy can move numeric loops out of Python bytecode.

**Non-goal:** this lesson does not train a neural network, guarantee application correctness, or establish universal Python/NumPy performance ratios. It supplies a small, inspectable foundation for later model lessons.

## 2. Problem statement and source snapshot

The source curriculum reports a scan of 541 Python files under `phases/*/*/code/`. The counts below are retained as the supplied curriculum snapshot. They are not a fresh scan of the current JDEQ-CORE branch and must not be represented as live repository telemetry.

| Construct | Files | Share |
|---|---:|---:|
| Function definitions | 541 | 100% |
| `if __name__ == "__main__":` | 529 | 98% |
| f-strings | 517 | 96% |
| Tuple unpacking | 448 | 83% |
| Classes | 379 | 70% |
| List comprehensions | 375 | 69% |
| Function type hints | 342 | 63% |
| Generator expressions | 326 | 60% |
| Slices | 314 | 58% |
| `lambda` | 175 | 32% |
| `try` / `except` | 120 | 22% |
| `with` statements | 96 | 18% |
| Dict comprehensions | 93 | 17% |
| Generator functions using `yield` | 14 | 3% |

The source also reports these module-usage counts: `from __future__ import annotations` in 340 files; `dataclasses` in 276; `math` in 187; `random` in 175; `json` in 126; `collections` in 70; and `itertools` in 4. The source says 187 files call `random.seed` or instantiate `random.Random`; it separately reports 100 global-seed calls and 96 private-generator constructions. These measures may overlap and must not be summed as unique files.

**Source inconsistency to resolve in teaching copy:** the source says no lesson calls `map()` or `filter()`, but its later speed exercise explicitly uses `map(operator.mul)`. This SOP treats that call as a benchmark contrast only. Comprehensions and generator expressions remain the preferred readable course patterns unless measurement justifies another form.

A future AST recount must record the exact commit SHA, file glob, exclusions, parser version, whether counts mean unique files or AST nodes, and all parse failures. Do not silently compare a new scan with this historical snapshot as though the scan conditions were identical.

## 3. Concept model: names, objects, storage, and iteration

### 3.1 Names refer to objects

Assignment binds a name to an object; it does not clone that object. If `alias = weights`, both names refer to the same list. A mutation through one name is visible through the other. Numbers, strings, and tuples are immutable; lists, dictionaries, and sets are mutable. Use `list(existing)` or another explicit copy operation when an independent container is required. A shallow copy does not recursively clone nested mutable elements.

```python
weights = [0.5, -1.2, 3.0]
alias = weights
alias[0] = 99.0
print(weights)  # [99.0, -1.2, 3.0]

independent = list(weights)
independent[1] = 0.0
print(weights, independent)
```

### 3.2 Repeated inner-list references

```python
bad_grid = [[0] * 3] * 2
bad_grid[0][0] = 1
print(bad_grid)  # [[1, 0, 0], [1, 0, 0]]

good_grid = [[0] * 3 for _ in range(2)]
good_grid[0][0] = 1
print(good_grid)  # [[1, 0, 0], [0, 0, 0]]
```

The outer list in the first expression contains two references to one inner list. The comprehension constructs a distinct inner list for each row. This distinction matters when later lessons build mutable matrices, batches, or per-sample state.

### 3.3 Python list versus NumPy array

On a typical 64-bit CPython build, a list stores references (commonly 8-byte pointers) and each Python float object commonly occupies 24 bytes, excluding list capacity and allocator overhead. A NumPy `float64` array stores raw 8-byte values contiguously. These figures are implementation/build examples, not guarantees of the Python language or every platform.

A list loop repeatedly follows object references, dispatches Python bytecode, performs type/operation handling, and creates Python-level numeric objects. NumPy can perform array arithmetic in compiled loops over typed contiguous buffers. Depending on the NumPy build and CPU, some kernels may use SIMD. SIMD use is not guaranteed for every operation or build.

`sys.getsizeof(x)` reports the shallow size of `x`; it does not recursively count every object reachable from a container. `tracemalloc` traces Python memory allocations and provides a useful peak for Python-level comparisons, but it is not a complete process-RSS, native-library, or GPU-memory measurement.

### 3.4 A list holds all values; a generator yields on demand

A list comprehension materializes all values before the next statement. A generator expression or generator function yields one value when requested. A list therefore retains memory proportional to the materialized values; a generator object can be small, but the iterator may retain references to its input and suspended frame. Do not interpret the generator object's shallow size as the total memory of the pipeline.

A generator is single-pass. Once exhausted, it does not restart itself. A training loop that requires replay must create a new iterable/iterator for each epoch:

```python
for epoch in range(2):
    for batch in batches(read_records_again(), batch_size=32):
        train_step(batch)
```

Passing the same already-consumed generator into both epochs is a silent defect: the second epoch receives no examples.

## 4. The ten curriculum modules

### Module 01 — AST, idioms, and standard modules

**Learning target:** recognize the recurring language constructs and know which standard-library module provides each capability.

| Module | Main use in AI engineering |
|---|---|
| `ast` | Parse source and inspect syntax trees without executing source code |
| `__future__` | Postpone annotation evaluation with `annotations` |
| `dataclasses` | Define typed records and configuration objects |
| `math` | Scalar mathematical operations |
| `random` | Reproducible pseudo-random sampling and synthetic data |
| `json` | Structured dataset/configuration serialization |
| `collections` | `Counter`, `defaultdict`, and bounded `deque` |
| `itertools` | Lazy iterator composition such as `islice`, `chain`, `product`, and version-gated `batched` |

`ast.parse` builds a syntax tree; `ast.walk` visits nodes. An AST scan can count whether a file contains `ast.ListComp`, `ast.Yield`, or `ast.With`. Count each file once per construct, even when the file has multiple matching nodes. Static AST presence does not prove runtime behavior.

### Module 02 — Object references and memory model

**Learning target:** distinguish a variable name from the referenced object and distinguish shallow container size from total retained memory.

Use identity checks (`is`) only when object identity is the question. Use equality (`==`) for value equivalence. Use immutable tuples for fixed record features and avoid accidental aliasing for nested mutable containers. Use NumPy contiguous arrays when the workload is numeric, large enough to amortize call overhead, and the chosen algorithm benefits from vectorization.

### Module 03 — Three silent defects and containment

**Defect A: shared references**

Symptom: two names or two nested rows unexpectedly change together. Corrective action: construct independent containers and be explicit about shallow versus deep copy requirements.

**Defect B: mutable default arguments**

```python
def add_bad(item, bucket=[]):
    bucket.append(item)
    return bucket


def add_good(item, bucket=None):
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket
```

Python evaluates a function's default object when the `def` statement executes, not on every call. A mutable default can therefore carry state across calls. Use `None` (or a dedicated sentinel) and allocate inside the function.

For dataclasses, use `field(default_factory=list)` or a suitable zero-argument factory. A factory is called when each instance needs its field default.

**Defect C: exhausted generator**

```python
def countdown(n):
    while n > 0:
        yield n
        n -= 1

gen = countdown(3)
print(list(gen))  # [3, 2, 1]
print(list(gen))  # []
```

Corrective action: create the generator again for each epoch or pass a reusable iterable/factory rather than a consumed iterator. Tests must demonstrate the second epoch receives data.

### Module 04 — Collections, unpacking, slices, comprehensions

| Type | Ordered | Mutable | Typical use |
|---|---|---|---|
| `list` | Yes | Yes | Samples, losses, weights |
| `tuple` | Yes | No | Fixed shapes and immutable records |
| `dict` | Insertion order | Yes | Configurations, vocabularies, JSON rows |
| `set` | No positional order | Yes | Uniqueness and membership |

```python
shape = (32, 784)
batch_size, n_features = shape
first, *middle, last = [1, 2, 3, 4, 5]
x, y = 1.0, 3.0
x, y = y, x

config = {"lr": 0.01, "epochs": 5}
config["seed"] = 7
vocab = set(["the", "cat", "the"])
print(f"{batch_size=} {n_features=} lr={config['lr']:.0e}")
```

Slices use `sequence[start:stop:step]`; `stop` is excluded. A list slice creates a new list and copies its element references. List/dict/set comprehensions construct a collection; a generator expression yields values lazily. Nested comprehensions run in the same order as their nested loops. `zip(*matrix)` unpacks rows as positional arguments and pairs columns.

```python
scores = [0.91, 0.42, 0.77, 0.15, 0.66]
labels = [1 if score >= 0.5 else 0 for score in scores]
high = [score for score in scores if score > 0.6]
squares = {i: i * i for i in range(4)}
lengths = {len(word) for word in ["a", "bb", "cc", "ddd"]}
sum_sq = sum(score * score for score in scores)  # generator expression

matrix = [[1, 2, 3], [4, 5, 6]]
transposed = [list(column) for column in zip(*matrix)]
flat = [value for row in matrix for value in row]
```

`collections.Counter` counts hashable labels/tokens, `defaultdict(list)` simplifies grouping, and `deque(maxlen=...)` maintains a bounded recent-history window. `itertools.product` creates a parameter grid, `chain` concatenates iterables lazily, and `islice` takes a bounded section from any iterator. The toolkit exposes `collection_iterator_examples()` as a compact executable example of these types.

### Module 05 — Functions, closures, and dataclasses

A function may use positional, default, and keyword-only parameters. A bare `*` in a parameter list makes following parameters keyword-only; this prevents positional values from silently changing roles.

```python
def clip(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def train(data: Sequence[Record], *, learning_rate: float = 0.01,
          epochs: int = 3) -> str:
    return f"{len(data)} samples, lr={learning_rate}, epochs={epochs}"


def make_scaler(factor: float):
    def scale(values: Sequence[float]) -> list[float]:
        return [value * factor for value in values]
    return scale
```

A closure retains variables from the scope that created it. The standardizer in Module 09 is a closure: it retains training means and scales, then applies them to both training and test rows.

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Record:
    features: tuple[float, ...]
    label: int

@dataclass
class TrainConfig:
    learning_rate: float = 0.01
    epochs: int = 5
    hidden: list[int] = field(default_factory=lambda: [64, 32])
```

`frozen=True` prevents ordinary field reassignment on the dataclass instance; it does not magically deep-freeze arbitrary nested mutable objects. A tuple feature field is therefore an appropriate immutable record representation. Type annotations document expected values and assist static tools; Python does not automatically enforce every annotation at runtime.

`__len__` and `__getitem__` let Python's sequence protocol support `len(dataset)`, indexing, and legacy iteration-by-index. A map-style dataset can expose these methods without implementing an explicit `__iter__` method, provided it raises `IndexError` at the end.

```python
class SquaresDataset:
    def __init__(self, size: int):
        self.size = size

    def __len__(self) -> int:
        return self.size

    def __getitem__(self, index: int) -> tuple[int, int]:
        if not 0 <= index < self.size:
            raise IndexError(index)
        return index, index * index
```

### Module 06 — Iterators, context managers, exceptions

`iter(iterable)` obtains an iterator. `next(iterator)` requests one item. Exhaustion raises `StopIteration`; a `for` loop handles that termination protocol.

```python
numbers = [10, 20, 30]
iterator = iter(numbers)
print(next(iterator), next(iterator), next(iterator))
try:
    next(iterator)
except StopIteration:
    print("no more items")
```

A generator function contains `yield`. Calling it returns a generator object; the function body runs as the caller requests values. CSV streaming uses a file context manager and `csv.DictReader`, so file cleanup occurs even when parsing fails.

```python
import csv
from pathlib import Path

def stream_records(path):
    with Path(path).open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            yield row
```

Use `contextlib.contextmanager` when a generator-shaped setup/yield/finally block is clearer than a dedicated class. Catch the specific exception expected (`ValueError`, `KeyError`, `OSError`, etc.). Avoid bare `except:` because it also catches control-flow exceptions such as `KeyboardInterrupt`. Raise precise input errors without printing or embedding raw dataset rows. `raise ... from None` is appropriate when the public error should replace an implementation-level conversion traceback; preserve exception chaining when the original cause is operationally useful.

```python
def parse_label(text: str) -> int:
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"label must be an integer, got {text!r}") from None
```

`sys.getsizeof` is shallow. `tracemalloc.start()`, `get_traced_memory()`, snapshots, and `stop()` measure traced Python allocations. Do not label the result process RSS, total C-extension memory, or GPU memory.

```python
import sys

as_list = [i * i for i in range(100_000)]
as_generator = (i * i for i in range(100_000))
print(sys.getsizeof(as_list), sys.getsizeof(as_generator))
# This reports the shallow list/generator objects, not every referenced integer
# or the full retained object graph. Use tracemalloc for a traced peak comparison.
```

```python
from contextlib import contextmanager
import time

@contextmanager
def timer(label: str):
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"{label}: {elapsed_ms:.1f} ms")

with timer("sum of squares"):
    total = sum(i * i for i in range(200_000))
```

### Module 07 — Type hints, modules, main guard, files, sorting

Use `Sequence[T]` when the function needs sequence operations such as `len()` and indexing. Use `Iterable[T]` when the function only needs to iterate. Use `Iterator[T]` when it returns a single-pass iterator. `from __future__ import annotations` postpones annotation evaluation in the supported Python version.

Every `.py` file is a module. The `if __name__ == "__main__":` guard runs the command-line entry point only when the file is executed as the main program, not when imported by tests.

Use `pathlib.Path` to compose paths and specify `encoding="utf-8"` for text I/O. Use `csv.DictReader`/`DictWriter`; open CSV files with `newline=""` so the CSV module manages newline handling correctly. CSV fields are strings and must be converted explicitly. JSON retains numeric types. Validate required, missing, and extra columns before training.

`sorted`, `min`, and `max` accept `key=`. Tuple keys provide stable multi-criteria sort behavior. Python's sort is stable: equal keys preserve their prior order.

```python
rows = [
    {"text": "great movie", "label": 1, "score": 0.93},
    {"text": "boring plot", "label": 0, "score": 0.12},
    {"text": "fine acting", "label": 1, "score": 0.58},
]
by_score = sorted(rows, key=lambda row: row["score"], reverse=True)
by_label_then_text = sorted(rows, key=lambda row: (-row["label"], row["text"]))
```

JSON and CSV use different value contracts. `json.loads` preserves numeric values; `csv.DictReader` returns strings and conversion is explicit. The target toolkit demonstrates both paths and rejects mismatched row fields.

### Module 08 — Bytecode overhead and standard-library equivalents

`dis.dis(function)` displays bytecode for inspection. Exact opcode names and output vary by Python release; teach the repeated interpreter work, not a fixed instruction-count threshold.

```python
import dis

def dot_loop(a, b):
    total = 0.0
    for x, y in zip(a, b):
        total += x * y
    return total

dis.dis(dot_loop)
```

| Built in this lesson | Standard library counterpart | Version note |
|---|---|---|
| `mean` | `statistics.fmean` | Available in Python 3.8+ |
| population `std` | `statistics.pstdev` | Standard library |
| dot product | `math.sumprod` | Added in Python 3.12 |
| batches | `itertools.batched` | Added in Python 3.12 |
| timing helper | `timeit.repeat` | Standard benchmark helper |
| memory measurement | `tracemalloc` | Traces Python allocations |

The task baseline is Python 3.11+, so the toolkit must keep its own `dot` and `batches` implementations. Python 3.12 examples are optional comparison paths. `math.sumprod` can use extended precision for float/mixed inputs; its final low-order bits can differ from a hand-written reduction.

Benchmark protocol:

1. Define equivalent inputs, dtype, and output contract.
2. Exclude data generation from the measured function unless data generation is part of the task.
3. Run repeated measurements and report the minimum or a distribution with the method named.
4. Include Python/NumPy versions, CPU, operating environment, array size, and warm-up approach.
5. Do not promote a single laptop's 30 ms / sub-millisecond observation into an acceptance threshold.

### Module 09 — Build It toolkit and nearest-centroid pipeline

The target toolkit is `modules/repo-gits-asi-roadmap/code/python_ai_toolkit.py`. It uses only the Python standard library for required behavior and tests. NumPy remains optional.

**Canonical data model**

`Record(features: tuple[float, ...], label: int)` is a frozen data record. It validates that features are finite and non-empty and that the label is an integer.

**Loader/saver contract**

- `row_to_record`: validates exact feature/label keys and converts numeric fields.
- `stream_records`: yields CSV records one row at a time; a new call creates a new iterator.
- `load_records`: returns a list for CSV or JSON. JSON parsing materializes the JSON document.
- `save_records`: writes CSV or JSON; refuses to overwrite an existing path unless `overwrite=True` is explicitly supplied to the function.
- CSV always uses `newline=""` and explicit UTF-8.
- Errors identify row number and schema problem, not raw row contents.

**Deterministic split**

`train_test_split(items, test_fraction=0.2, seed=0)` shuffles indices using `random.Random(seed)`. It does not mutate the input list. The same items and seed yield the same split in a compatible runtime. The rounded test size is clamped so both partitions contain at least one record. A dataset with fewer than two rows is rejected.

Avoid global `random.seed()` in reusable libraries because unrelated code shares that global random state. Store the selected seed alongside experiment metadata when reproducibility matters.

**Mini-batches**

`batches(items, batch_size, drop_last=False)` validates `batch_size` before returning the lazy iterator. `itertools.islice` consumes only enough input to form the next batch. A smaller last batch is retained by default; `drop_last=True` drops it. Call `batches()` again for each epoch.

**Pure-Python math**

- `dot(a, b)` uses `zip(a, b, strict=True)` so unequal lengths fail rather than silently truncate.
- `mean(values)` rejects an empty sequence.
- `std(values)` computes population standard deviation with denominator `n`, matching `statistics.pstdev`.
- `make_standardizer(train_rows)` computes column statistics once and returns a closure. Constant columns use scale `1.0` so division by zero is avoided.
- The split occurs before fitting the standardizer. Only training rows are passed to it. The same fitted closure is then applied to train and test records.

**Nearest-centroid baseline**

`fit_centroids` consumes training records in mini-batches, accumulating per-class feature sums and counts. `predict` uses squared Euclidean distance and `min(..., key=...)`. Equal-distance ties are resolved by mapping insertion order; this deterministic tie behavior is not a calibrated probabilistic decision. `accuracy` is a simple test metric, not a production model evaluation protocol.

### Module 10 — NumPy vectorization, broadcasting, and audit

NumPy is optional and must be installed only in the user's authorized virtual environment. The three target repository artifacts and standard-library self-test must not require it.

```python
import numpy as np

X = np.array([[1.0, 100.0], [2.0, 300.0], [3.0, 500.0]])
mu = X.mean(axis=0)
sigma = X.std(axis=0)
Z = (X - mu) / sigma

row_norms = np.sqrt((X ** 2).sum(axis=1, keepdims=True))
normalized = X / row_norms
```

Broadcasting compares trailing dimensions first. Dimensions are compatible when equal or when at least one side is `1`; missing leading dimensions behave as `1`. `axis=0` reduces rows and returns one statistic per feature. `axis=1` reduces columns and returns one statistic per row. `keepdims=True` retains a singleton axis for broadcasting with the original matrix.

| Left shape | Right shape | Result |
|---|---|---|
| `(3, 2)` | `(2,)` | `(3, 2)` |
| `(3, 2)` | `(3, 1)` | `(3, 2)` |
| `(3, 2)` | `(3,)` | incompatible; trailing dimensions `2` and `3` cannot broadcast |

Broadcasting avoids needless copies in the ordinary mechanism, but an expression can still create a large result/intermediate array. Broadcasting is not automatically the lowest-memory algorithm. Select the representation based on the shape contract and memory budget.

Floating-point addition is not associative under finite precision. The pure-Python dot product and NumPy `a @ b` may differ in low-order bits because the reduction order and implementation differ. Compare with a tolerance justified by the problem rather than exact equality.

## 5. Build It — six implementation steps

The lesson UI reports five progress checkpoints. Use these checkpoint boundaries for learner progress; the six implementation steps below are the work sequence within them.

| Checkpoint | Learner evidence | Completion condition |
|---|---|---|
| C1 — Core idioms | Collection/unpacking/comprehension exercises and the three silent-bug reproducers | Learner explains object identity, mutable defaults and one-shot generators |
| C2 — Data contract | `Record`, CSV/JSON read/write, row schema validation | CSV/JSON round-trip and malformed-row checks pass |
| C3 — Reproducible pipeline | Private seeded split and lazy batches | Split is repeatable; epoch iterator is recreated; batch sizes are correct |
| C4 — Pure-Python model baseline | Dot/mean/std, train-only standardizer, nearest-centroid model | Shape and leakage invariants pass on a small fixture |
| C5 — Performance and audit | Timing/memory measurements, NumPy broadcasting, review prompt, exercises and quiz | Learner explains observed performance and passes the post-lesson quiz |

Progress must remain `0 of 5` until actual learner checkpoints are recorded. A proposed artifact package does not mark course progress as completed.

| Step | Build | Required evidence |
|---|---|---|
| 1 | `Record`, `row_to_record`, CSV/JSON load and save | CSV/JSON round-trip; schema rejection; UTF-8 and CSV newline behavior |
| 2 | `train_test_split` with `random.Random(seed)` | Same seed gives same result; different seed can differ; original list unchanged |
| 3 | `batches` using `islice` and `drop_last` | Expected sizes for 10 rows / batch size 4 are `[4, 4, 2]`; drop-last gives `[4, 4]` |
| 4 | `dot`, `mean`, `std`, `make_standardizer` | Dot length mismatch fails; scalar math matches stdlib reference; train means approximately zero |
| 5 | `fit_centroids` and `predict` | Class centroid values and predictions match small hand-computable fixture |
| 6 | Time and memory measurements | Repeated timing; traced memory; no fixed timing threshold |

Reference CLI commands from repository root:

```powershell
python modules/repo-gits-asi-roadmap/code/python_ai_toolkit.py --self-test
python modules/repo-gits-asi-roadmap/code/python_ai_toolkit.py --demo --seed 8
python modules/repo-gits-asi-roadmap/code/python_ai_toolkit.py --numpy-demo
python modules/repo-gits-asi-roadmap/code/python_ai_toolkit.py --review-prompt
```

The first two commands require only the standard library. The third command skips cleanly if NumPy is unavailable. The fourth prints the embedded code-review prompt. The commands above are intended for an authorized feature-branch validation after Stage 0 approval; they are not evidence of a run on PC-i5 until actual terminal output is provided.

The original course companion entry points remain external to this Task 098 allowlist and must not be rewritten by this task:

```bash
python3 phases/00-setup-and-tooling/13-python-for-ai-engineering/code/main.py
npx tsx phases/00-setup-and-tooling/13-python-for-ai-engineering/code/main.ts
```

## 6. Use It — standard library and NumPy comparison

The standard library provides `statistics.fmean`, `statistics.pstdev`, `timeit.repeat`, and `tracemalloc`. In Python 3.12+, `math.sumprod` and `itertools.batched` provide direct counterparts to two functions built here. Because the required baseline is Python 3.11+, do not unconditionally import either 3.12 function in the canonical toolkit.

```python
import statistics
import sys

values = [2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]
print(statistics.fmean(values), statistics.pstdev(values))

if sys.version_info >= (3, 12):
    import math
    from itertools import batched
    print(math.sumprod([1.0, 2.0, 3.0], [4.0, 5.0, 6.0]))
    print(list(batched(range(10), 4)))
```

For NumPy comparison, create equal-sized `float64` arrays using a local seeded generator, compute the pure-Python and vectorized results, and report the absolute difference. Keep array construction and `.tolist()` conversion outside the timed interval when comparing the arithmetic kernels themselves. Perform warm-up and repeated timing if a result is intended to support an engineering decision. Compare results with numerical tolerance.

The speed and memory figures in the source lesson are laptop observations, not guaranteed results. For small arrays, Python call/setup overhead can exceed the advantage of vectorization. For large numeric arrays, contiguous typed storage and compiled loops can reduce overhead substantially. A memory-heavy broadcast intermediate can erase some of the benefit.

## 7. Ship It — prompt-python-review

The requested curriculum names `outputs/prompt-python-review.md`. That file path is **not** in the Task 098 artifact allowlist. To avoid unapproved scope expansion, the complete prompt text is embedded as `REVIEW_PROMPT` in `python_ai_toolkit.py`, is printable with `--review-prompt`, and is reproduced here as the review contract. Creating a standalone `outputs/prompt-python-review.md` in JDEQ-CORE requires a Change Order that expands the allowlist.

The review prompt must check:

1. Shared references and mutable default arguments.
2. Generators reused after exhaustion across training epochs.
3. Unseeded or globally shared random state.
4. Statistics fitted from test data or the combined train/test dataset.
5. Pure-Python loops over large numeric arrays where vectorization is justified.
6. `zip` truncation and feature-shape mismatches.
7. CSV/JSON schema and numeric conversion defects.
8. Materialization versus streaming and correct interpretation of memory tools.
9. Floating-point comparison and reduction-order behavior.
10. Findings with severity, location, evidence, impact, remediation, and a regression test.

A review prompt is an advisory artifact. It does not replace tests, static analysis, independent audit, or L0 approval.

## 8. Exercises (five)

1. **Seed behavior:** run `run_demo(seed=8)` and again with a different seed. Identify which output lines are invariant (dataset size and split sizes, for this fixed count/fraction) and which data/model values may change. Explain why the input list remains unchanged.
2. **Median:** implement `median(values)` using pure Python. Compare with `statistics.median` for odd and even lengths, empty input, duplicate values, and negative values.
3. **Streaming memory:** implement or extend `stream_records(path)` for a 200,000-row CSV. Compare peak traced Python allocation for streaming and `load_records`. State what `tracemalloc` does and does not count.
4. **Matrix-vector multiplication:** implement `matvec` in pure Python and NumPy. Compare dimensions 4, 64, and 1024. Find the crossover on the test machine; record Python, NumPy, CPU, and methodology. Do not generalize the crossover to all machines.
5. **AST construct scan:** scan only `phases/*/*/code/*.py` using `ast.parse` and `ast.walk`. Count unique files containing `ast.ListComp`, `ast.Yield`, and `ast.With`. Compare with the supplied 541-file snapshot only after matching commit, glob, exclusions, parser and counting rule.

For every exercise: state the expected result before execution, use the smallest controlled fixture, test boundary values, and keep evidence separate from interpretation.

## 9. Knowledge checks and answer key

### Pre-Lesson Check

**Question:** One training script produces a different split on each run. Which change makes the split reproducible?

- Use a larger test fraction.
- **Shuffle indices using `random.Random(42)`.**
- Call `random.shuffle` twice.
- Convert the dataset to a tuple.

### Mid-Lesson Check

1. A generator function call returns a generator object; its body advances when `next()` is requested.
2. `batches(range(10), 4)` with `drop_last=False` produces batch sizes `4, 4, 2`.
3. A Python loop over numbers pays interpreter dispatch/type/object overhead per element; compiled array kernels can perform the numeric loop outside Python bytecode.

### Post-Lesson Quiz

1. For `def add(item, bucket=[]): ...`, calling `add(1)` and then `add(2)` without an explicit bucket returns `[1, 2]` on the second call because the same default list is reused.
2. Means and standard deviations for standardization must be fitted from the training split only, then applied unchanged to the test split.

The quiz is passed only when the learner correctly explains both the result and the underlying state/data-flow reason. A guessed multiple-choice selection without explanation does not demonstrate mastery.

## 10. Key terms

| Term | Operational meaning |
|---|---|
| Iterable | Object accepted by `iter()` and usable in a `for` loop |
| Iterator | Stateful cursor that yields one item per `next()` and then raises `StopIteration` |
| Generator | Single-pass iterator created by a `yield` function or generator expression |
| Comprehension | Expression that constructs a list, set, or dictionary from an iterable |
| Closure | Function retaining names from the scope that created it |
| Dataclass | Class decorator that generates methods such as `__init__` and `__repr__` from fields |
| Context manager | Object that provides setup/cleanup around a `with` block |
| Seed | Initial state for a pseudo-random generator sequence |
| Vectorization | Applying an operation to an array so the library performs the element loop |
| Broadcasting | NumPy shape-compatibility mechanism using equal or size-one trailing dimensions |
| Data leakage | Information from outside the permitted training data influencing a learned transform or evaluation |

## 11. Verification and acceptance matrix

| ID | Check | Acceptance condition | Evidence |
|---|---|---|---|
| V01 | Python baseline | Syntax and runtime compatible with Python 3.11+ | `python --version`, AST/compile result |
| V02 | Standard library | Required toolkit and self-test do not import NumPy | dependency inspection and self-test |
| V03 | Three silent bugs | Reproducer and correction for each; regression assertions pass | self-test output |
| V04 | Record schema | CSV and JSON round-trip; malformed rows fail without raw row leakage | self-test and test output |
| V05 | Split | Seeded split repeatable and input unchanged | self-test |
| V06 | Batch iterator | default and drop-last sizes correct; each epoch obtains a fresh iterator | self-test |
| V07 | Strict vector math | unequal lengths raise; mean/std agree with stdlib within declared numerical contract | self-test |
| V08 | No data leakage | standardizer fit input contains training rows only | code path review and targeted test |
| V09 | Nearest centroid | hand-computable fixture gives expected centroid and prediction | self-test |
| V10 | Memory methodology | shallow size and traced peak are labelled accurately | SOP and CLI output |
| V11 | Timing methodology | equivalent workload, repeated runs, no universal threshold | benchmark report |
| V12 | NumPy optional | absent NumPy is an explicit skip, not failure of core tests | optional-dependency run |
| V13 | Broadcast shapes | compatible/incompatible examples match documented rules | code review/test |
| V14 | Review prompt | all required findings and report fields present | embedded prompt inspection |
| V15 | AST inventory | scan path, parser version, commit and unique-file rule stated | scan report if run |
| V16 | Git integrity | only three allowlisted paths in diff; no whitespace errors | `git diff --check`, path audit |
| V17 | Recovery | backups and hashes validated before overwriting existing targets | SPDCCA manifest |
| V18 | Governance | Stage 0 CO-098 and L0 approval, GATE_04, DOLA and L0 decision enforced | approval and review records |

**Completion condition:** all applicable technical checks are `PASS`; optional NumPy check may be `SKIPPED_NOT_INSTALLED`; no check may be reported `PASS` without evidence. Repository integration remains `COMPLETED_PENDING_REVIEW` until independent audit and governance decisions are complete.

## 12. ASI Development Roadmap, REPO, and GITS mapping

### WBS — five engineering phases

| Phase | Weight | Scope |
|---|---:|---|
| A — Foundation and AST Inventory | 15% | Repository baseline, AST scope and source provenance, data contracts |
| B — Python Idiom and Correctness Core | 25% | Object model, collections, silent bugs, functions, dataclasses, iterators, exceptions, I/O |
| C — Data Toolkit and Model Pipeline | 20% | Record loader/saver, seeded split, mini-batches, pure-Python math, standardizer, nearest centroid |
| D — Profiling, NumPy and Deterministic Verification | 25% | Bytecode, time/memory profiling, vectorization/broadcasting, AST and behavioral tests |
| E — Commissioning and Governance Handover | 15% | Manifest/SOP reconciliation, hashes, PR, audit, DOLA and L0 handover |

The percentages are planning weights, not implementation progress or a claim of ASI achievement.

### REPO — four Pyramids

| Pyramid | Lesson application | Main control |
|---|---|---|
| P1 Identity | Record schema, module ID, function signatures, Python baseline | Stable interfaces and explicit types |
| P2 Lineage | AST snapshot provenance, RNG seed, split, transform-fit scope, Git commit/PR | Reproducible source and data lineage |
| P3 Semantic | References, iterator state, strict dimensions, serialization contracts, standardization, broadcasting | No silent truncation or leakage |
| P4 Succession | Standard-library core, Python 3.11/3.12 compatibility, optional NumPy and portable SOP | Reuse across environments without hidden dependencies |

### GITS — four Engines

| Engine | Lesson application | Evidence |
|---|---|---|
| G1 Identity | Task 098, actor, repository, feature branch, three-path allowlist | Commit identity and changed-path report |
| G2 Integrity | SHA-256, JSON parse, Python AST/compile, self-test, round-trip, diff check | Machine-readable validation results |
| G3 Governance | Stage 0 approval, PR review, GATE_04, DOLA and L0 decision | Approval and review records |
| G4 Recovery | SPDCCA backup before overwrite, append-only L6, evidence-backed rollback | Backup manifest, hashes and recovery record |

### Literature alignment

| Reference | Engineering transfer | Boundary of the claim |
|---|---|---|
| arXiv:2605.09045 — Containment Verification | Enforce authorization at the framework/action boundary; Stage 0 rejects unauthorized mutation | Paper's formal guarantee applies to its modeled/verified boundary, not automatically to this repository |
| arXiv:2601.17789 — NSVIF | Translate requirements into atomic, inspectable constraints and deterministic validators | No NSVIF solver is implemented by this lesson |
| arXiv:2603.26722 — Brain-inspired AI for Edge Intelligence | Treat memory efficiency and edge deployment as system-level constraints | The review does not make every Python/NumPy optimization neuromorphic |
| arXiv:2503.06027 — On-Device AI Models | Demonstrate resource-constrained local execution and optional acceleration | No edge deployment benchmark is performed by this module |
| arXiv:2607.04697 — AI Agent Pull Requests on GitHub | Serial task branch, changed-path review, explicit integration gate | Empirical PR statistics are not a prediction of this repository's exact conflict probability |
| arXiv:2608.21516 — Neuro-Formal Verification | Stage static representation checks, tests and review rather than relying on an LLM verdict alone | The paper notes formalization itself can be unsound; these checks are not a universal formal proof |

The current handoff does not include the canonical MJD-DC-S-02-REV1 terminology register. This proposal therefore uses established software-engineering and AI-engineering vocabulary and does not invent a private 13-unit taxonomy.

## 13. Repository artifact scope and governance

Exactly three paths are proposed for Task 098 materialization:

1. `modules/repo-gits-asi-roadmap/lessons/phase00_lesson13_python_for_ai_engineering.json`
2. `modules/repo-gits-asi-roadmap/code/python_ai_toolkit.py`
3. `docs/python_for_ai_engineering_sop.md`

The curriculum also names `outputs/prompt-python-review.md`. Its full content is embedded in `REVIEW_PROMPT` in the Python module and in this SOP. It is not a fourth repository target because it is absent from the supplied allowlist. Adding that file requires a scope Change Order. The existing TypeScript `main.ts` is outside this task's allowlist and must not be modified.

The handoff supplies baseline `fd5beee2d348c770c02f0485a7581a8e80c277cb` as `BY_EVIDENCE_PASTE`; AG-07 must verify the live remote SHA read-only after Stage 0 is authorized. A baseline mismatch is a HOLD, not an invitation to reset or clean the repository.

Required state sequence:

`AG-07 execution → AG-04 + AG-06 GATE_04 audit → DOLA AG-02 governance review → L0 final decision`

No direct push to `main`, no auto-merge, no self-approval, no GATE_04 bypass, and no claim of closure based only on a successful script or open PR. The L6 chain is append-only; its live tail and canonical hash method must be read and verified before any append. Unknown schema or unknown hash method means HOLD.

## 14. Further reading

- Python Tutorial — Data Structures; Classes; Iterators and Generators.
- Python Standard Library — `dataclasses`, `collections`, `itertools`, `csv`, `json`, `random`, `statistics`, `timeit`, `tracemalloc`, and `dis`.
- Python documentation — Sorting Techniques and the `random` module.
- PEP 255 — Simple Generators.
- NumPy User Guide — Broadcasting.
- Harris et al., “Array programming with NumPy,” *Nature* 585 (2020).
- The six research references listed in the literature-alignment matrix; verify the latest arXiv version before citing them in future revisions.

## 15. Task 098 planning status

| Item | State |
|---|---|
| Ten curriculum modules | `DESIGNED` |
| WBS 5 phases | `MAPPED — 100% PLANNING WEIGHT` |
| REPO 4 Pyramids | `MAPPED` |
| GITS 4 Engines | `MAPPED` |
| Three target artifacts | `SPECIFIED` |
| Python toolkit self-test in planning sandbox | `PASS` (not PC-i5 evidence) |
| JSON manifest structural parse | `PASS` (planning artifact validation) |
| Live repository baseline | `UNKNOWN — REQUIRES AG-07 READ-ONLY CHECK` |
| CO-098 issued | `NOT PROVIDED` |
| Repository mutation / commit / PR / L6 append | `NOT PERFORMED` |
| GATE_04 / DOLA / L0 acceptance | `PENDING` |

**Final planning state:** `PROPOSAL_PENDING_REVIEW`  
**Current handoff gate:** `GATE_01_EVALUASI_KRITIS`  
**Next gate:** `GATE_02_PERBANDINGAN_OPSI`  
**Execution remains blocked until a new L0 Change Order ending in `-098` and explicit execution approval are supplied.**
