# Lesson 13 - Numerical Stability
Task: MJD-TC-20261207-AG07-L013-001
Baseline: Dynamic Origin/Main
- variance_naive float32 yields -65536.0
- variance_stable ddof=0 yields 2/3