from __future__ import annotations

import argparse
import ast
import csv
import json
import math
import operator
import random
import statistics
import tempfile
import time
import tracemalloc
from collections import Counter, defaultdict, deque
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from itertools import chain, islice, product
from pathlib import Path
from typing import TypeVar

T = TypeVar('T')

REVIEW_PROMPT = '''# Python for AI Engineering — Code Review Prompt

Review the supplied Python source or diff for correctness, reproducibility,
memory behavior, data leakage, and avoidable numeric-loop overhead.

Return each finding as: severity (BLOCKER/HIGH/MEDIUM/LOW), location,
evidence, impact, smallest safe remediation, and a deterministic regression test.

Required checks:
1. Shared references, aliases, shallow copies, and repeated-inner-list multiplication.
2. Mutable function defaults and dataclass defaults; prefer None initialization or
   dataclasses.field(default_factory=...).
3. Generator exhaustion across training epochs; recreate iterables when replay is intended.
4. Reproducibility: prefer private random.Random(seed), not shared global RNG state.
5. Data leakage: fit standardization and every learned transform on training data only.
6. Shape integrity: use zip(..., strict=True) where silent truncation is incorrect.
7. CSV/JSON contracts: headers, row schema, numeric conversion, UTF-8, newline=''.
8. Memory: distinguish materialized lists, lazy iterators, sys.getsizeof, tracemalloc,
   and process RSS.
9. Performance: profile before optimizing; do not assume NumPy wins on tiny workloads.
10. Floating-point reduction order: use justified tolerances rather than exact equality.

Do not infer runtime success from static inspection. Do not claim tests ran without
execution evidence. Never expose raw dataset rows, secrets, tokens, or private paths.
'''


@dataclass(frozen=True, slots=True)
class Record:
    features: tuple[float, ...]
    label: int

    def __post_init__(self) -> None:
        if not self.features:
            raise ValueError('features must not be empty')
        if not all(math.isfinite(value) for value in self.features):
            raise ValueError('features must be finite numbers')
        if isinstance(self.label, bool) or not isinstance(self.label, int):
            raise TypeError('label must be an integer')


@dataclass
class TrainConfig:
    learning_rate: float = 0.01
    epochs: int = 5
    hidden: list[int] = field(default_factory=lambda: [64, 32])


def _unique_json_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate JSON object key: {key!r}')
        result[key] = value
    return result


def row_to_record(row: Mapping[str, object], feature_names: Sequence[str],
                  label_field: str = 'label', *, row_number: int = 1) -> Record:
    """Validate one row and convert it to the canonical Record shape."""
    expected = set(feature_names) | {label_field}
    missing, extra = sorted(expected - set(row)), sorted(set(row) - expected)
    if missing or extra:
        raise ValueError(f'row schema mismatch at row {row_number}: '
                         f'missing={missing}, extra={extra}')
    try:
        features = tuple(float(row[name]) for name in feature_names)
        raw_label = row[label_field]
        label = int(raw_label)
        if isinstance(raw_label, float) and raw_label != label:
            raise ValueError('non-integral label')
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f'invalid numeric value at row {row_number}') from None
    return Record(features, label)


def stream_records(path: str | Path, label_field: str = 'label') -> Iterator[Record]:
    """Stream CSV rows; calling this function again creates a fresh iterator."""
    source = Path(path)
    if source.suffix.lower() != '.csv':
        raise ValueError('stream_records supports CSV files only')
    with source.open('r', newline='', encoding='utf-8') as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames
        if not headers:
            raise ValueError('CSV file has no header')
        if len(headers) != len(set(headers)):
            raise ValueError('CSV header contains duplicate field names')
        if label_field not in headers:
            raise ValueError(f'missing label field {label_field!r}')
        names = tuple(name for name in headers if name != label_field)
        if not names:
            raise ValueError('dataset must contain at least one feature')
        for row_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f'CSV row has extra fields at row {row_number}')
            yield row_to_record(row, names, label_field, row_number=row_number)


def load_records(path: str | Path, label_field: str = 'label') -> list[Record]:
    source = Path(path)
    if source.suffix.lower() == '.csv':
        return list(stream_records(source, label_field))
    if source.suffix.lower() != '.json':
        raise ValueError(f'unsupported file type: {source.suffix!r}')
    try:
        rows = json.loads(source.read_text(encoding='utf-8'),
                          object_pairs_hook=_unique_json_pairs)
    except json.JSONDecodeError:
        raise ValueError('invalid JSON dataset') from None
    if not isinstance(rows, list):
        raise ValueError('JSON dataset must be an array of objects')
    if not rows:
        return []
    if not isinstance(rows[0], dict):
        raise ValueError('each JSON row must be an object')
    headers = list(rows[0])
    if label_field not in headers:
        raise ValueError(f'missing label field {label_field!r}')
    names = tuple(name for name in headers if name != label_field)
    if not names or len(names) != len(set(names)):
        raise ValueError('JSON feature columns are empty or duplicated')
    output: list[Record] = []
    for row_number, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise ValueError(f'JSON row {row_number} must be an object')
        output.append(row_to_record(row, names, label_field, row_number=row_number))
    return output


def save_records(records: Iterable[Record], path: str | Path, *,
                 overwrite: bool = False) -> Path:
    destination = Path(path)
    suffix = destination.suffix.lower()
    if suffix not in {'.csv', '.json'}:
        raise ValueError(f'unsupported file type: {destination.suffix!r}')
    if destination.exists() and not overwrite:
        raise FileExistsError(f'refusing to overwrite {destination.name}')
    data = list(records)
    width = len(data[0].features) if data else 0
    if any(len(row.features) != width for row in data):
        raise ValueError('inconsistent feature count')
    names = [f'x{i}' for i in range(width)]
    destination.parent.mkdir(parents=True, exist_ok=True)
    if suffix == '.json':
        payload = [{**dict(zip(names, row.features, strict=True)),
                    'label': row.label} for row in data]
        destination.write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')
    elif suffix == '.csv':
        with destination.open('w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=[*names, 'label'])
            writer.writeheader()
            for row in data:
                item = dict(zip(names, row.features, strict=True))
                item['label'] = row.label
                writer.writerow(item)
    return destination


def collection_iterator_examples() -> dict[str, object]:
    """Exercise Counter/defaultdict/deque and chain/product/islice idioms."""
    labels = ["cat", "dog", "cat", "bird", "cat", "dog"]
    positions: defaultdict[str, list[int]] = defaultdict(list)
    for index, label in enumerate(labels):
        positions[label].append(index)
    recent: deque[float] = deque(maxlen=3)
    for loss in (2.0, 1.5, 1.2, 1.1, 0.9):
        recent.append(loss)
    return {
        "counts": Counter(labels).most_common(2),
        "positions": dict(positions),
        "recent": list(recent),
        "grid": list(product((0.1, 0.01), (16, 32))),
        "chained": list(chain((1, 2), (3,), (4, 5))),
        "slice": list(islice(range(100), 5, 10)),
    }


def train_test_split(items: Sequence[T], test_fraction: float = 0.2,
                     seed: int = 0) -> tuple[list[T], list[T]]:
    if not 0.0 < test_fraction < 1.0:
        raise ValueError('test_fraction must be strictly between 0 and 1')
    if len(items) < 2:
        raise ValueError('need at least two items')
    indices = list(range(len(items)))
    random.Random(seed).shuffle(indices)
    n_test = min(max(1, round(len(items) * test_fraction)), len(items) - 1)
    return ([items[i] for i in indices[n_test:]],
            [items[i] for i in indices[:n_test]])


def _batch_iter(iterator: Iterator[T], batch_size: int,
                drop_last: bool) -> Iterator[list[T]]:
    while True:
        batch = list(islice(iterator, batch_size))
        if not batch or (drop_last and len(batch) < batch_size):
            return
        yield batch


def batches(items: Iterable[T], batch_size: int,
            drop_last: bool = False) -> Iterator[list[T]]:
    # This outer function validates immediately; generator bodies are lazy.
    if isinstance(batch_size, bool) or not isinstance(batch_size, int):
        raise TypeError('batch_size must be an integer')
    if batch_size < 1:
        raise ValueError('batch_size must be at least 1')
    return _batch_iter(iter(items), batch_size, drop_last)


def dot(a: Iterable[float], b: Iterable[float]) -> float:
    return sum(x * y for x, y in zip(a, b, strict=True))


def mean(values: Sequence[float]) -> float:
    if not values:
        raise ValueError('mean() needs at least one value')
    return sum(values) / len(values)


def std(values: Sequence[float]) -> float:
    """Population standard deviation; denominator is n, as in pstdev."""
    if not values:
        raise ValueError('std() needs at least one value')
    center = mean(values)
    return math.sqrt(sum((value - center) ** 2 for value in values) / len(values))


def make_standardizer(rows: Sequence[Sequence[float]]):
    """Fit train-only column statistics and return a closure for later rows."""
    if not rows or not rows[0]:
        raise ValueError('standardizer needs non-empty training rows')
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError('inconsistent training row width')
    columns = list(zip(*rows, strict=True))
    centers = tuple(mean(column) for column in columns)
    scales = tuple(s if s > 0.0 else 1.0
                   for s in (std(column) for column in columns))

    def standardize(row: Sequence[float]) -> tuple[float, ...]:
        if len(row) != width:
            raise ValueError(f'expected {width} features, got {len(row)}')
        return tuple((value - center) / scale
                     for value, center, scale in zip(row, centers, scales, strict=True))
    return standardize


def fit_centroids(records: Iterable[Record], *,
                  batch_size: int = 48) -> dict[int, tuple[float, ...]]:
    sums: dict[int, list[float]] = {}
    counts: Counter[int] = Counter()
    width: int | None = None
    for batch in batches(records, batch_size):
        for row in batch:
            if width is None:
                width = len(row.features)
            if len(row.features) != width:
                raise ValueError('record feature counts are inconsistent')
            sums.setdefault(row.label, [0.0] * len(row.features))
            for index, value in enumerate(row.features):
                sums[row.label][index] += value
            counts[row.label] += 1
    if not counts:
        raise ValueError('fit_centroids needs at least one record')
    return {label: tuple(value / counts[label] for value in total)
            for label, total in sums.items()}


def predict(record: Record, centroids: Mapping[int, Sequence[float]]) -> int:
    if not centroids:
        raise ValueError('predict needs at least one centroid')
    def distance(center: Sequence[float]) -> float:
        if len(center) != len(record.features):
            raise ValueError('centroid feature count mismatch')
        return sum((a - b) ** 2 for a, b in zip(record.features, center, strict=True))
    return min(centroids, key=lambda label: distance(centroids[label]))


def accuracy(records: Sequence[Record], centroids: Mapping[int, Sequence[float]]) -> float:
    if not records:
        raise ValueError('accuracy needs at least one record')
    return sum(predict(row, centroids) == row.label for row in records) / len(records)


def _dot_index(a: Sequence[float], b: Sequence[float]) -> float:
    if len(a) != len(b):
        raise ValueError('dot inputs must have equal lengths')
    total = 0.0
    for index in range(len(a)):
        total += a[index] * b[index]
    return total


def _dot_map(a: Sequence[float], b: Sequence[float]) -> float:
    if len(a) != len(b):
        raise ValueError('dot inputs must have equal lengths')
    return sum(map(operator.mul, a, b))  # benchmark contrast, not default style


def best_time(function, *args, repeat: int = 5) -> float:
    if repeat < 1:
        raise ValueError('repeat must be at least 1')
    samples = []
    for _ in range(repeat):
        start = time.perf_counter()
        function(*args)
        samples.append(time.perf_counter() - start)
    return min(samples)


def peak_bytes(function) -> int:
    """Trace Python allocations; this is not total process RSS."""
    started_here = not tracemalloc.is_tracing()
    if started_here:
        tracemalloc.start()
    else:
        tracemalloc.reset_peak()
    try:
        function()
        return tracemalloc.get_traced_memory()[1]
    finally:
        if started_here:
            tracemalloc.stop()


def scan_python_constructs(paths: Iterable[str | Path]) -> dict[str, int]:
    wanted = {'list_comprehension': ast.ListComp,
              'yield': ast.Yield, 'with_statement': ast.With}
    matches: dict[str, set[Path]] = {name: set() for name in wanted}
    for path_value in paths:
        path = Path(path_value)
        try:
            tree = ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
        except (OSError, UnicodeError, SyntaxError) as exc:
            raise ValueError(f'AST scan failed for {path.name}: {type(exc).__name__}') from None
        nodes = list(ast.walk(tree))
        for name, node_type in wanted.items():
            if any(isinstance(node, node_type) for node in nodes):
                matches[name].add(path)
    return {name: len(paths_found) for name, paths_found in matches.items()}


def self_test() -> None:
    # Aliasing and repeated-inner-list bug.
    original = [1, 2]
    alias = original
    alias[0] = 9
    assert original == [9, 2]
    copy = list(original)
    copy[1] = 7
    assert original == [9, 2]
    bad_grid = [[0] * 2] * 2
    bad_grid[0][0] = 1
    assert bad_grid[1][0] == 1
    good_grid = [[0] * 2 for _ in range(2)]
    good_grid[0][0] = 1
    assert good_grid[1][0] == 0

    collection_examples = collection_iterator_examples()
    assert collection_examples['counts'][0] == ('cat', 3)
    assert collection_examples['recent'] == [1.2, 1.1, 0.9]
    assert collection_examples['slice'] == [5, 6, 7, 8, 9]

    first, second = TrainConfig(), TrainConfig()
    first.hidden.append(16)
    assert second.hidden == [64, 32]

    def one_pass():
        yield from range(3)
    stream = one_pass()
    assert list(stream) == [0, 1, 2] and list(stream) == []
    assert [[len(b) for b in batches(range(5), 2)] for _ in range(2)] == [[2, 2, 1]] * 2

    items = list(range(10))
    assert train_test_split(items, seed=42) == train_test_split(items, seed=42)
    assert items == list(range(10))
    assert [len(b) for b in batches(range(10), 4)] == [4, 4, 2]
    assert [len(b) for b in batches(range(10), 4, True)] == [4, 4]
    assert dot([1, 2, 3], [4, 5, 6]) == 32
    try:
        dot([1, 2], [3])
    except ValueError:
        pass
    else:
        raise AssertionError('dot must reject unequal lengths')

    values = [2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]
    assert mean(values) == statistics.fmean(values)
    assert std(values) == statistics.pstdev(values)
    scale = make_standardizer([(1, 100), (2, 300), (3, 500)])
    scaled = [scale(row) for row in [(1, 100), (2, 300), (3, 500)]]
    assert all(abs(mean([row[i] for row in scaled])) < 1e-12 for i in (0, 1))

    records = [Record((-2.0, -20.0), 0), Record((-1.0, -10.0), 0),
               Record((1.0, 10.0), 1), Record((2.0, 20.0), 1)]
    centers = fit_centroids(iter(records), batch_size=3)
    assert centers == {0: (-1.5, -15.0), 1: (1.5, 15.0)}
    assert accuracy(records, centers) == 1.0

    with tempfile.TemporaryDirectory(prefix='py-ai-eng-test-') as temp:
        csv_path, json_path = Path(temp) / 'records.csv', Path(temp) / 'records.json'
        save_records(records, csv_path)
        save_records(records, json_path)
        assert load_records(csv_path) == records == load_records(json_path)
        assert list(stream_records(csv_path)) == records
        try:
            save_records(records, csv_path)
        except FileExistsError:
            pass
        else:
            raise AssertionError('save_records must refuse overwrite by default')
    print('SELF_TEST: PASS')


def run_demo(seed: int = 8) -> None:
    rng = random.Random(seed)
    records = []
    for index in range(400):
        label = index % 2
        center = -1.0 if label == 0 else 1.0
        records.append(Record((center + rng.gauss(0, .55),
                               center * 10 + rng.gauss(0, 4)), label))
    with tempfile.TemporaryDirectory(prefix='py-ai-eng-demo-') as temp:
        csv_path, json_path = Path(temp) / 'data.csv', Path(temp) / 'data.json'
        save_records(records, csv_path)
        save_records(records, json_path)
        csv_ok = load_records(csv_path) == records
        json_ok = load_records(json_path) == records
    train, test = train_test_split(records, seed=seed)
    scale = make_standardizer([row.features for row in train])
    train_scaled = [Record(scale(row.features), row.label) for row in train]
    test_scaled = [Record(scale(row.features), row.label) for row in test]
    raw_centers = fit_centroids(train)
    scaled_centers = fit_centroids(train_scaled)
    rng_bench = random.Random(seed)
    left = [rng_bench.random() for _ in range(20_000)]
    right = [rng_bench.random() for _ in range(20_000)]
    timings = [(name, best_time(fn, left, right, repeat=5) * 1000)
               for name, fn in (('index_loop', _dot_index), ('zip_generator', dot),
                                ('map_operator', _dot_map))]
    list_peak = peak_bytes(lambda: sum([i * i for i in range(50_000)]))
    gen_peak = peak_bytes(lambda: sum(i * i for i in range(50_000)))
    print('Python for AI engineering: standard-library toolkit')
    print(f'data     {len(records)} rows; CSV={csv_ok}; JSON={json_ok}')
    print(f'split    {len(train)} train, {len(test)} test; input preserved={len(records) == 400}')
    print(f'batches  size 48: {[len(batch) for batch in batches(train, 48)]}')
    train_means = [mean([scale(row.features)[i] for row in train]) for i in (0, 1)]
    print(f'scale    train means after standardization: {[round(v, 10) for v in train_means]}')
    print(f'model    nearest-centroid accuracy raw={accuracy(test, raw_centers):.3f}; '
          f'standardized={accuracy(test_scaled, scaled_centers):.3f}')
    print('speed    dot product, best of 5 (machine-specific):')
    for name, elapsed in timings:
        print(f'           {name:18} {elapsed:8.3f} ms')
    print(f'memory   tracemalloc peak list={list_peak:,} B; generator={gen_peak:,} B')
    print('NOTE     observations only; no machine-independent performance threshold.')


def numpy_demo(size: int = 1_000_000) -> None:
    try:
        import numpy as np
    except ImportError:
        print('NUMPY_DEMO: SKIPPED (NumPy is optional and not installed)')
        return
    rng = np.random.default_rng(0)
    a, b = rng.random(size), rng.random(size)
    a_list, b_list = a.tolist(), b.tolist()
    started = time.perf_counter(); pure = dot(a_list, b_list)
    py_ms = (time.perf_counter() - started) * 1000
    started = time.perf_counter(); vector = float(a @ b)
    np_ms = (time.perf_counter() - started) * 1000
    print(f'pure Python {py_ms:8.3f} ms')
    print(f'NumPy       {np_ms:8.3f} ms')
    print(f'difference  {abs(pure - vector):.3e}')
    print(f'dtype={a.dtype} itemsize={a.itemsize} nbytes={a.nbytes}')
    print('NOTE: timing depends on CPU, NumPy build, BLAS, warm-up, and workload size.')


def main() -> int:
    parser = argparse.ArgumentParser(description='Python for AI Engineering toolkit')
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--demo', action='store_true')
    parser.add_argument('--numpy-demo', action='store_true')
    parser.add_argument('--review-prompt', action='store_true')
    parser.add_argument('--seed', type=int, default=8)
    args = parser.parse_args()
    ran = False
    if args.self_test:
        self_test(); ran = True
    if args.demo:
        run_demo(args.seed); ran = True
    if args.numpy_demo:
        numpy_demo(); ran = True
    if args.review_prompt:
        print(REVIEW_PROMPT); ran = True
    if not ran:
        parser.print_help()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
