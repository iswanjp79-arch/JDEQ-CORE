# Skill: Model Monitoring & Drift Guard (P02-L20)
- **Four Layers**: System health, inputs, predictions, outcomes.
- **Drift Types**: Covariate (`P(x)`), prior (`P(y)`), concept (`P(y|x)` after delayed labels).
- **Guardrails**: Bonferroni alpha correction, effect-size threshold, persistence streak `k=2`, no automatic retraining.