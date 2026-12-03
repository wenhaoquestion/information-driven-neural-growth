# Supplementary decision counts

Before the official deployment replay, we included a descriptive binary decision at issued probability ≥0.5 for each forecast arm. We report alerts, false alerts, misses and errors for the archive's original event definition. This threshold assigns equal unit cost to both mistakes. It assumes no domain-specific action value and plays no role in model selection or the registered log-loss comparison. The deployment ledger retains the original forecasts for other decision costs.

The warm audit stores the main probability and logit issued before the current label. The label then supplies the residual and the likelihood evidence. Growing interactions start at zero. Each admission records the first later forecast carrying the term and the first forecast where removing its coefficient changes the issued probability.
