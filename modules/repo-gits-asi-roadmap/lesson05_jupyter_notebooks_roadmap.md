# Lesson 05: Jupyter Notebooks Roadmap

## WBS Phases
- **Phase A (15%)**: Environment & Kernel Basics. Understanding the Jupyter Kernel.
- **Phase B (25%)**: Cell Execution & Magic Commands. `%timeit`, `%%time`, `%matplotlib inline`, `%env`.
- **Phase C (20%)**: Memory Hygiene & Profiling. `del` + `gc.collect()`, `tracemalloc`.
- **Phase D (25%)**: Notebook to Script Transition. "Explore in notebooks, ship in scripts". Extract deterministic functions to `.py`.
- **Phase E (15%)**: Cloud Offload & Security. Sanitizing data before Google Colab. Ephemeral storage.

## Core Concepts
- **Command Mode vs Edit Mode**: Understanding keyboard shortcuts and context.
- **Hidden State**: Out-of-order execution leads to stale state. Always use `Kernel > Restart & Run All` before sharing or committing.
- **Memory Leaks**: Notebooks hold onto variables. Clear them explicitly.

## Internal Civil Engineering Application
- **QTO/RAB**: Explore data in notebooks using pandas (if available), but extract final calculation logic to `qto_calculator.py`.
- **Project Scheduling**: Plot Gantt charts in Colab, but save final deterministic schedules via local scripts.