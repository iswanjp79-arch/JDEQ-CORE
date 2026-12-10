# Phase 00 - Lesson 02: Git & Collaboration

## Learning Objectives
- Configure Git identity safely.
- Master git status, add, commit, fetch, pull.
- Create isolated experiment branches.
- Understand merge and commit DAG.
- Protect main from direct experimental changes.
- Create and validate .gitignore.
- Navigate repository history.

## Build It Workflow
1. git clone <repo>
2. git status
3. Create feature branch: git checkout -b feat/experiment
4. git add <file>
5. git commit -m "message"
6. git push --set-upstream origin feat/experiment
7. Open Pull Request (never push directly to main)

## Use It Workflow
- git fetch -> download changes without merging
- git pull -> fetch + merge
- git log --oneline -> browse history
- git show --stat <sha> -> inspect commit

## .gitignore Rules
Managed block: `# BEGIN MICO-JDEQ-LESSON02-ARTIFACT-PROTECTION`
- .venv/, node_modules/, __pycache__/, *.py[cod]
- target/, .pytest_cache/, .mypy_cache/, .ruff_cache/
- .ipynb_checkpoints/, *.pt, *.pth, *.safetensors, *.gguf

## Exercises
1. Create a feature branch and commit a new file.
2. Attempt to add a *.pt file - verify it is ignored.
3. Inspect commit DAG with git log --graph --oneline --all.

## Pre-Lesson Quiz
1. What is the purpose of version control?
2. Define a repository.

## Post-Lesson Quiz
1. Correct order of add/commit/push?
2. What does git checkout -b do?
3. Why exclude model checkpoints from Git?

## WBS & Commissioning
- Phase A Foundation (15%): Repository Identity
- Phase B Collaboration (25%): Feature Branch + PR Governance
- Phase C Artifact Protection (20%): .gitignore policy
- Phase D Lineage & Integrity (25%): Commit DAG + SHA-256
- Phase E Commissioning (15%): Acceptance Record