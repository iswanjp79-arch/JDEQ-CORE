# Skill: P03-L01 Synaptic Gatekeeper (ASI-QAI Neural Mesh Prototype)
- **Module ID:** `P03-L01-SYNAPTIC-GATEKEEPER`
- **Role:** Advisory workload router (`advisory_only: true`); never overrides `DeterministicPolicyGate` or L0 authority.
- **Core Math:** Single Perceptron ($z = w \cdot x + b$, step $z \ge 0$), Constructive XOR (`OR` + `NAND` -> `AND`), and 2-Layer Sigmoid MLP trained with Binary Cross-Entropy backpropagation.
- **Security & Edge Invariants:** `NODE-01` central training only; edge nodes static inference only; `NODE-05` (`Infinix X653C`), `03_VAULT_KEYS`, `04_L4_DATA_VAULT`, and `CHAIN.jsonl` hard-blocked.
