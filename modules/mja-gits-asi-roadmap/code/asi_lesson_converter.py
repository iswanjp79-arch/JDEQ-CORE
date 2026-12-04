"""Deterministic lesson-to-package converter with fail-closed profiles."""
from __future__ import annotations
import argparse
import ast
import hashlib
import json
import re
import subprocess
import sys
import unittest
import py_compile
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

TASK_ID = "MJD-TC-20261205-AG03-PHASE01-L01-LINEAR-ALGEBRA-099"
PROFILE_ID = "linear-algebra-intuition"
GENERIC_PROFILE_ID = "generic"
WBS = [
    {"phase": "A", "name": "Foundation", "weight_percent": 15,
     "objective": "Deterministic vector/tensor schema, dimension and finite-value validation"},
    {"phase": "B", "name": "Toolchain Core", "weight_percent": 25,
     "objective": "Python/Julia parity for vector/matrix operations, RREF and Gram-Schmidt"},
    {"phase": "C", "name": "AI Compute", "weight_percent": 20,
     "objective": "Matrix acceleration comparison, subspace projection, attention and LoRA"},
    {"phase": "D", "name": "Integration and Verification", "weight_percent": 25,
     "objective": "Rank-deficiency checks, orthonormality invariants and deterministic tests"},
    {"phase": "E", "name": "Commissioning and Handover", "weight_percent": 15,
     "objective": "Package, provenance, SHA-256 evidence and governed handover"},
]
GENERIC_WBS = [
    {"phase": "A", "name": "Foundation", "weight_percent": 15, "objective": "Parse source, declare lesson identity, prerequisites and acceptance inputs"},
    {"phase": "B", "name": "Core Architecture", "weight_percent": 25, "objective": "Map lesson concepts to reusable domain interfaces and artifacts"},
    {"phase": "C", "name": "Domain Capability", "weight_percent": 20, "objective": "Bind registered domain implementation and workflow profile"},
    {"phase": "D", "name": "Integration and Verification", "weight_percent": 25, "objective": "Apply profile-specific static checks, tests and evidence constraints"},
    {"phase": "E", "name": "Commissioning and Handover", "weight_percent": 15, "objective": "Package outputs, hashes, lineage and governance handoff"},
]
REPO_PYRAMIDS = [
    {"id": "P1", "name": "Identity", "scope": "Canonical module metadata, schema, version and task identity"},
    {"id": "P2", "name": "Lineage", "scope": "Phase 00 Python for AI Engineering -> Phase 01 Lesson 01 dependency lineage"},
    {"id": "P3", "name": "Semantic", "scope": "Vector meaning, embedding geometry, dot products and similarity semantics"},
    {"id": "P4", "name": "Succession", "scope": "Stable interfaces intended for downstream Phase 01 Lessons 02-22"},
]
GITS_ENGINES = [
    {"id": "G1", "name": "Identity", "scope": "Task, artifact, branch, author and version identity"},
    {"id": "G2", "name": "Integrity", "scope": "SHA-256, deterministic unit tests and mathematical invariants"},
    {"id": "G3", "name": "Governance", "scope": "Stage 0, branch-only changes, review gates and protected surfaces"},
    {"id": "G4", "name": "Recovery", "scope": "SPDCCA backup, verified restore point and controlled rollback"},
]
PROGRESS_FACTORS = {
    "NOT_STARTED": 0.0,
    "IN_PROGRESS": 0.0,
    "IMPLEMENTED": 0.5,
    "VERIFIED": 0.8,
    "ACCEPTED": 0.9,
    "COMMISSIONED": 1.0,
}
ALLOWED_CODE_ARTIFACTS = {
    "linear_algebra_asi_engine.py",
    "linear_algebra_asi_engine.jl",
}
PROFILE_CODE_SHA256 = {
    "linear_algebra_asi_engine.py": "88f425ab966e158882ca805ee25af2d5161508da56f43c2f48a7078aa127d7e0",
    "linear_algebra_asi_engine.jl": "a0d604513dcc980f2f1609038b2c07de177ccb124c7852d17705e9fec653f347",
}

PROFILE_REGISTRY = {
    GENERIC_PROFILE_ID: {
        "wbs": GENERIC_WBS,
        "code_files": (),
        "test_adapter": None,
        "purpose": "metadata-only conversion for arbitrary supported JSON/Markdown lessons",
    },
    PROFILE_ID: {
        "wbs": WBS,
        "code_files": tuple(sorted(ALLOWED_CODE_ARTIFACTS)),
        "test_adapter": "linear-algebra-self-tests-v1",
        "purpose": "registered Python/Julia linear algebra implementation and invariant suite",
    },
}

@dataclass(frozen=True)
class LessonRecord:
    title: str
    phase: str
    lesson_number: int | None
    languages: tuple[str, ...]
    objectives: tuple[str, ...]
    source_format: str

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def _read_source(path: Path) -> tuple[str, str]:
    if not path.is_file():
        raise FileNotFoundError(f"source file does not exist: {path}")
    suffix = path.suffix.lower()
    raw = path.read_text(encoding="utf-8")
    if suffix == ".json":
        return raw, "json"
    if suffix in {".md", ".markdown", ".txt"}:
        return raw, "markdown"
    raise ValueError("unsupported source format; use JSON or Markdown")

def _walk_strings(value: Any, key_hint: str = "") -> list[str]:
    found: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            if str(key).lower() in {"learning_objectives", "objectives", "learning_goals"}:
                if isinstance(child, list):
                    found.extend(str(item).strip() for item in child if str(item).strip())
            else:
                found.extend(_walk_strings(child, str(key)))
    elif isinstance(value, list):
        for child in value:
            found.extend(_walk_strings(child, key_hint))
    return found

def parse_json_source(raw: str) -> LessonRecord:
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("lesson JSON root must be an object")
    course = data.get("course", data)
    if not isinstance(course, dict):
        raise ValueError("course metadata must be an object")
    title = str(course.get("lesson_title") or course.get("title") or data.get("title") or "").strip()
    if not title:
        raise ValueError("lesson title missing from JSON metadata")
    phase = str(course.get("phase") or data.get("phase") or "UNSPECIFIED").strip()
    raw_number = course.get("lesson_number", data.get("lesson_number"))
    number = int(raw_number) if raw_number is not None else None
    languages_raw = course.get("languages", data.get("languages", []))
    languages = tuple(str(item) for item in languages_raw) if isinstance(languages_raw, list) else ()
    objectives = tuple(_walk_strings(data))
    return LessonRecord(title, phase, number, languages, objectives, "json")

def parse_markdown_source(raw: str) -> LessonRecord:
    lines = raw.splitlines()
    headings = [line.strip() for line in lines if line.lstrip().startswith("#")]
    title = ""
    for heading in headings:
        candidate = re.sub(r"^#+\s*", "", heading).strip()
        if candidate and candidate.lower() not in {"the concept", "build it", "use it", "ship it"}:
            title = candidate
            break
    if not title:
        raise ValueError("Markdown lesson title missing; add a top-level heading")
    phase_match = re.search(r"(?im)^\s*(?:phase|fase)\s*[:#-]?\s*([0-9]+)", raw)
    phase = f"Phase {phase_match.group(1)}" if phase_match else "UNSPECIFIED"
    number_match = re.search(r"(?i)lesson\s+(\d+)", raw)
    number = int(number_match.group(1)) if number_match else None
    languages_match = re.search(r"(?im)^\s*Languages?\s*:\s*(.+)$", raw)
    languages = tuple(part.strip() for part in languages_match.group(1).split(",")) if languages_match else ()
    objective_block = re.search(
        r"(?is)(?:learning objectives|tujuan pembelajaran)\s*(.*?)(?=\n\s*#{1,6}\s|\Z)", raw
    )
    objectives: list[str] = []
    if objective_block:
        for line in objective_block.group(1).splitlines():
            cleaned = re.sub(r"^\s*(?:[-*+] |\d+[.)] )", "", line).strip()
            if cleaned:
                objectives.append(cleaned)
    return LessonRecord(title, phase, number, languages, tuple(objectives), "markdown")

def parse_lesson(path: Path) -> tuple[LessonRecord, str]:
    raw, source_format = _read_source(path)
    lesson = parse_json_source(raw) if source_format == "json" else parse_markdown_source(raw)
    return lesson, raw

def build_blueprint(lesson: LessonRecord, *, profile: str) -> dict[str, Any]:
    profile_config = PROFILE_REGISTRY.get(profile)
    if profile_config is None:
        raise ValueError(f"HOLD_UNSUPPORTED_LESSON_PROFILE: {profile}")
    selected_wbs = profile_config["wbs"]
    if sum(item["weight_percent"] for item in selected_wbs) != 100:
        raise AssertionError("WBS weights must total 100")
    return {
        "document_control": {
            "task_id": TASK_ID,
            "title": lesson.title,
            "version": "1.0.0-proposal",
            "status": "PROPOSAL_PENDING_REVIEW",
            "execution_mode": "PLANNING_ONLY_ZERO_MUTATION",
            "profile": profile,
        },
        "course": {
            "phase": lesson.phase,
            "lesson_number": lesson.lesson_number,
            "languages": list(lesson.languages),
            "learning_objectives": list(lesson.objectives),
        },
        "asi_development_roadmap": {
            "wbs": selected_wbs,
            "progress_factors": PROGRESS_FACTORS,
            "implementation_progress": {item["phase"]: {"status": "NOT_STARTED", "factor": 0.0} for item in selected_wbs},
        },
        "repo_4_pyramids": REPO_PYRAMIDS,
        "gits_4_engines": GITS_ENGINES,
        "code_contract": {
            "registered_profile": profile,
            "profile_purpose": profile_config["purpose"],
            "python": "linear_algebra_asi_engine.py" if profile == PROFILE_ID else None,
            "julia": "linear_algebra_asi_engine.jl" if profile == PROFILE_ID else None,
            "converter": "asi_lesson_converter.py",
            "test_policy": "profile-bound validators only; never execute arbitrary source extracted from a lesson",
            "unregistered_code_policy": "HOLD; a reviewed profile adapter and tests must be registered before executable artifacts can be tested",
        },
        "governance": {
            "stage_0_required": True,
            "l0_approval_required_for_mutation": True,
            "change_order_suffix": "-099",
            "merge_to_main": False,
            "l6_append": "only after established schema and authorized lifecycle gate are verified",
        },
    }

def validate_code_artifacts(paths: list[Path], *, profile: str = PROFILE_ID,
                            run_tests: bool = False, require_julia: bool = False) -> dict[str, Any]:
    profile_config = PROFILE_REGISTRY.get(profile)
    if profile_config is None:
        raise ValueError(f"HOLD_UNSUPPORTED_LESSON_PROFILE: {profile}")
    result: dict[str, Any] = {"profile": profile, "test_adapter": profile_config["test_adapter"], "artifacts": [], "python_tests": "NOT_REQUESTED", "julia_tests": "NOT_REQUESTED"}
    if profile == GENERIC_PROFILE_ID:
        if paths:
            raise ValueError("generic profile has no executable code adapter; register a reviewed profile first")
        result["status"] = "METADATA_PACKAGE_ONLY_NO_CODE_ADAPTER"
        result["python_tests"] = "NOT_APPLICABLE_NO_CODE_ADAPTER"
        result["julia_tests"] = "NOT_APPLICABLE_NO_CODE_ADAPTER"
        if run_tests or require_julia:
            raise ValueError("generic profile cannot run code tests without a registered code adapter")
        return result
    if {path.name for path in paths} != set(profile_config["code_files"]):
        raise ValueError("linear-algebra profile requires exactly the Python and Julia engine artifacts")
    for path in paths:
        if path.name not in ALLOWED_CODE_ARTIFACTS:
            raise ValueError(f"code artifact not in profile allowlist: {path.name}")
        if not path.is_file():
            raise FileNotFoundError(path)
        artifact_hash = sha256_file(path)
        expected_hash = PROFILE_CODE_SHA256[path.name]
        if artifact_hash != expected_hash:
            raise ValueError(f"PROFILE_CODE_HASH_MISMATCH: {path.name}")
        item: dict[str, Any] = {"name": path.name, "sha256": artifact_hash, "bytes": path.stat().st_size}
        if path.suffix == ".py":
            source = path.read_text(encoding="utf-8")
            ast.parse(source, filename=path.name, feature_version=(3, 11))
            item["python_ast"] = "PASS"
        else:
            item["julia_static"] = "HASH_AND_ENCODING_ONLY"
        result["artifacts"].append(item)

    if run_tests:
        python_path = next((p for p in paths if p.suffix == ".py"), None)
        julia_path = next((p for p in paths if p.suffix == ".jl"), None)
        if python_path is None:
            raise ValueError("profile requires linear_algebra_asi_engine.py")
        with tempfile.TemporaryDirectory(prefix="asi-converter-pyc-") as temp_dir:
            compiled_path = Path(temp_dir) / (python_path.stem + ".pyc")
            try:
                py_compile.compile(str(python_path), cfile=str(compiled_path), doraise=True)
            except py_compile.PyCompileError as exc:
                raise RuntimeError(f"PY_COMPILE_FAILED: {exc.msg}") from exc
        python_test = subprocess.run(
            [sys.executable, str(python_path), "--self-test"],
            capture_output=True, text=True, check=False,
        )
        if python_test.returncode != 0:
            raise RuntimeError(f"PYTHON_PROFILE_TEST_FAILED: {python_test.stdout}\n{python_test.stderr}")
        result["python_tests"] = "PASS"
        result["python_test_output"] = (python_test.stdout + python_test.stderr).strip()
        if julia_path is not None:
            try:
                julia = subprocess.run(["julia", "--version"], capture_output=True, text=True, check=False)
            except FileNotFoundError:
                julia = None
            if julia is None or julia.returncode != 0:
                result["julia_tests"] = "NOT_RUN_RUNTIME_MISSING"
                if require_julia:
                    raise RuntimeError("JULIA_RUNTIME_REQUIRED_BUT_NOT_AVAILABLE")
            else:
                julia_test = subprocess.run(
                    ["julia", "--startup-file=no", str(julia_path), "--self-test"],
                    capture_output=True, text=True, check=False,
                )
                if julia_test.returncode != 0:
                    raise RuntimeError(f"JULIA_PROFILE_TEST_FAILED: {julia_test.stdout}\n{julia_test.stderr}")
                result["julia_tests"] = "PASS"
                result["julia_test_output"] = (julia_test.stdout + julia_test.stderr).strip()
    return result

def _canonical_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"

def _render_sop_summary(lesson: LessonRecord, blueprint: dict[str, Any]) -> str:
    objective_lines = [f"- {item}" for item in lesson.objectives] or ["- Learning objectives were not present in the input; review required."]
    wbs_lines = [
        f"- **{item['phase']} — {item['name']} ({item['weight_percent']}%)**: {item['objective']}"
        for item in blueprint["asi_development_roadmap"]["wbs"]
    ]
    return "\n".join([
        f"# {lesson.title} — Generated Lesson SOP", "",
        f"**Phase:** {lesson.phase}  ",
        f"**Lesson number:** {lesson.lesson_number if lesson.lesson_number is not None else 'NOT_DECLARED'}  ",
        f"**Languages:** {', '.join(lesson.languages) if lesson.languages else 'NOT_DECLARED'}  ",
        f"**Task:** {TASK_ID}", "",
        "## Learning objectives", "", *objective_lines, "",
        "## WBS", "", *wbs_lines, "",
        "## REPO 4 Pyramids", "",
        *[f"- **{item['id']} {item['name']}**: {item['scope']}" for item in REPO_PYRAMIDS], "",
        "## GITS 4 Engines", "",
        *[f"- **{item['id']} {item['name']}**: {item['scope']}" for item in GITS_ENGINES], "",
        "## Code and validation contract", "",
        "Code artifacts are copied only from this registered profile. The converter validates syntax and invokes only profile-bound test commands. It does not execute source code extracted from lesson prose.", "",
        "## Governance", "",
        "This package is a proposal. It does not authorize repository mutation, Git push, merge or L6 append. Stage 0 and the task-specific L0 Change Order remain mandatory.", "",
    ])

def _render_tutor_prompt(lesson: LessonRecord, profile: str) -> str:
    if profile == PROFILE_ID:
        title = "prompt-linear-algebra-tutor"
        role = "You are a geometric linear algebra tutor for AI engineering."
        accuracy = [
            "- Distinguish raw dot product from cosine similarity.",
            "- Distinguish exact rank from numerical rank and condition number.",
            "- State when a formula requires a nonzero vector or compatible shapes.",
            "- Never turn a mathematical simplification into an unsupported production guarantee.",
        ]
        sequence = [
            "1. Explain the geometry in plain language.",
            "2. Define dimensions and write the formula.",
            "3. Work one small example by hand.",
            "4. Implement pure Python and Julia versions.",
            "5. State edge cases and numerical tolerances.",
            "6. Connect the operation to embeddings, attention, PCA or LoRA where relevant.",
            "7. Provide a deterministic test and ask the learner to predict its output.",
        ]
    else:
        title = "prompt-lesson-tutor"
        role = "You are a technical tutor. Teach only what the supplied lesson source supports."
        accuracy = [
            "- Preserve source terminology and distinguish source facts from added context.",
            "- Mark missing evidence as UNKNOWN rather than inventing details.",
            "- Do not claim code or runtime execution without an actual test result.",
            "- Do not expand the lesson beyond its registered profile constraints.",
        ]
        sequence = [
            "1. State the lesson goal and prerequisites.",
            "2. Explain each source concept using a small concrete example.",
            "3. Define technical terms and interfaces before using them.",
            "4. Show code only through a registered and tested code adapter.",
            "5. Identify edge cases and explicit limitations.",
            "6. Provide deterministic checks for the stated learning objectives.",
            "7. Ask one check-for-understanding question.",
        ]
    return "\n".join([
        f"# {title}", "",
        "[SYSTEM_ROLE]", role, "",
        "[SOURCE_CONTEXT]", f"Lesson: {lesson.title}", f"Phase: {lesson.phase}",
        f"Profile: {profile}", "",
        "[DECLARED_LEARNING_OBJECTIVES]",
        *[f"- {objective}" for objective in lesson.objectives], "",
        "[TEACHING_SEQUENCE]", *sequence, "",
        "[SAFETY_AND_ACCURACY]", *accuracy, "",
    ])

def convert_lesson(source_path: Path, code_paths: list[Path], output_dir: Path,
                   *, profile: str, run_tests: bool = False,
                   require_julia: bool = False) -> dict[str, Any]:
    lesson, raw = parse_lesson(source_path)
    blueprint = build_blueprint(lesson, profile=profile)
    code_report = validate_code_artifacts(code_paths, profile=profile, run_tests=run_tests, require_julia=require_julia)
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError("output directory must be absent or empty; no overwrite is performed")
    output_dir.mkdir(parents=True, exist_ok=True)
    source_hash = hashlib.sha256(raw.encode("utf-8")).hexdigest()

    package_files: list[Path] = []
    if code_paths:
        code_dir = output_dir / "code"
        code_dir.mkdir()
        for source_code in sorted(code_paths, key=lambda path: path.name):
            destination = code_dir / source_code.name
            destination.write_bytes(source_code.read_bytes())
            package_files.append(destination)

    manifest_path = output_dir / "lesson_manifest.json"
    manifest_path.write_text(_canonical_json(blueprint), encoding="utf-8", newline="\n")
    package_files.append(manifest_path)
    sop_path = output_dir / "lesson_sop.md"
    sop_path.write_text(_render_sop_summary(lesson, blueprint), encoding="utf-8", newline="\n")
    package_files.append(sop_path)
    prompt_filename = "prompt-linear-algebra-tutor.md" if profile == PROFILE_ID else "prompt-lesson-tutor.md"
    prompt_path = output_dir / prompt_filename
    prompt_path.write_text(_render_tutor_prompt(lesson, profile), encoding="utf-8", newline="\n")
    package_files.append(prompt_path)

    report = {
        "task_id": TASK_ID,
        "source": {"path_name": source_path.name, "format": lesson.source_format, "sha256": source_hash},
        "blueprint": blueprint,
        "code_validation": code_report,
        "limitations": [
            "Conversion is deterministic only for registered profiles and declared metadata.",
            "Unrecognized lesson types fail closed; arbitrary source code is never executed or synthesized.",
            "Code is copied from registered profile inputs after validation; it is not inferred from lesson prose.",
            "This report does not grant authority to mutate a Git repository or append L6 evidence.",
        ],
    }
    report_path = output_dir / "conversion_report.json"
    report_path.write_text(_canonical_json(report), encoding="utf-8", newline="\n")
    package_files.append(report_path)
    checksums = {str(path.relative_to(output_dir)).replace("\\", "/"): sha256_file(path)
                 for path in sorted(package_files)}
    checksum_manifest = {
        "algorithm": "SHA-256",
        "source_sha256": source_hash,
        "code_validation_sha256": {item["name"]: item["sha256"] for item in code_report["artifacts"]},
        "files": checksums,
    }
    (output_dir / "SHA256SUMS.json").write_text(_canonical_json(checksum_manifest), encoding="utf-8", newline="\n")
    return report

class ConverterTests(unittest.TestCase):
    def test_markdown_parse(self):
        lesson = parse_markdown_source(
            "# Linear Algebra Intuition\nPhase: 01\nLesson 1\nLanguages: Python, Julia\n"
            "## Learning Objectives\n- Build vector operations\n- Explain rank\n## Build It\n"
        )
        self.assertEqual(lesson.title, "Linear Algebra Intuition")
        self.assertEqual(lesson.phase, "Phase 01")
        self.assertEqual(lesson.lesson_number, 1)
        self.assertEqual(lesson.languages, ("Python", "Julia"))
        self.assertEqual(len(lesson.objectives), 2)
    def test_json_parse(self):
        lesson = parse_json_source(json.dumps({"course": {"title": "Lesson X", "phase": "Phase 1", "lesson_number": 1, "languages": ["Python"], "learning_objectives": ["vector"]}}))
        self.assertEqual(lesson.title, "Lesson X")
        self.assertIn("vector", lesson.objectives)
    def test_wbs_and_mappings(self):
        lesson = LessonRecord("Linear Algebra Intuition", "Phase 01", 1, ("Python", "Julia"), (), "markdown")
        blueprint = build_blueprint(lesson, profile=PROFILE_ID)
        self.assertEqual(sum(item["weight_percent"] for item in blueprint["asi_development_roadmap"]["wbs"]), 100)
        self.assertEqual([item["id"] for item in blueprint["repo_4_pyramids"]], ["P1", "P2", "P3", "P4"])
        self.assertEqual([item["id"] for item in blueprint["gits_4_engines"]], ["G1", "G2", "G3", "G4"])
    def test_generic_profile_creates_metadata_without_claiming_code_tests(self):
        lesson = LessonRecord("Lesson X", "Phase 1", 1, ("Python",), (), "markdown")
        blueprint = build_blueprint(lesson, profile=GENERIC_PROFILE_ID)
        report = validate_code_artifacts([], profile=GENERIC_PROFILE_ID)
        self.assertEqual(sum(item["weight_percent"] for item in blueprint["asi_development_roadmap"]["wbs"]), 100)
        self.assertEqual(report["python_tests"], "NOT_APPLICABLE_NO_CODE_ADAPTER")
        self.assertEqual(report["julia_tests"], "NOT_APPLICABLE_NO_CODE_ADAPTER")
    def test_unknown_profile_fails_closed(self):
        lesson = LessonRecord("X", "Phase 1", 1, (), (), "markdown")
        with self.assertRaisesRegex(ValueError, "HOLD_UNSUPPORTED_LESSON_PROFILE"):
            build_blueprint(lesson, profile="unregistered-profile")
    def test_code_hash_mismatch_fails_before_execution(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory(prefix="asi-converter-hash-test-") as temp_dir:
            altered = Path(temp_dir) / "linear_algebra_asi_engine.py"
            altered.write_text("raise RuntimeError('must not execute')\n", encoding="utf-8")
            julia_stub = Path(temp_dir) / "linear_algebra_asi_engine.jl"
            julia_stub.write_text("# not executed by this test\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "PROFILE_CODE_HASH_MISMATCH"):
                validate_code_artifacts([altered, julia_stub], run_tests=False)

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--source", type=Path)
    parser.add_argument("--code", type=Path, action="append", default=[])
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--profile", default=PROFILE_ID)
    parser.add_argument("--run-tests", action="store_true")
    parser.add_argument("--require-julia", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ConverterTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    if not args.source or not args.output_dir:
        parser.error("--source and --output-dir are required unless --self-test is used")
    try:
        report = convert_lesson(args.source, args.code, args.output_dir,
                                profile=args.profile, run_tests=args.run_tests,
                                require_julia=args.require_julia)
    except Exception as exc:
        print(f"CONVERSION_HOLD: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"status": "PROPOSAL_PACKAGE_GENERATED", "task_id": TASK_ID,
                      "output_dir": str(args.output_dir.resolve()),
                      "source_sha256": report["source"]["sha256"]}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
