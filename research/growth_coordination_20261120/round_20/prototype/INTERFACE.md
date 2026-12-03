# Using the same model with partial directional reports

The portable release contains the new meter head, the unchanged previous-round tree engine, independent row-level fixtures and both test suites in their project-relative layout. Use integer hours, a strictly interior four-state base in 00,10,01,11 order, and a binary predicate matrix. Only a first release supplies outcome bits. Copy the native pair and set each suppressed or unavailable component to −1 before passing it to any model. A surviving zero is a valid observed quiet reading. [Numerical API](API.md) · [Independent fixture](FIXTURE.md)

```python
from meter_head import MeterTreeHead

head = MeterTreeHead(width, "oo", delay, warm_blocks)
for t, (original_q, features) in enumerate(issues):
    if t >= delay:
        origin = t - delay
        save_settlement(head.release(origin, masked_feedback[origin]))
    save_original(head.issue(t, original_q, features))
for origin in range(max(0, len(issues) - delay), len(issues)):
    save_settlement(head.release(origin, masked_feedback[origin], terminal=True))
```

The caller constructs its calendar from complete pairs in masked feedback. Latent or naturally recorded assessment labels belong to the evaluator and never enter a directional head or that calendar. The common root and fixed warm tree use complete pairs from arrived warm releases. A partial pair in later feedback can change a historical fit or fresh gate under its registered objective, while split support still requires complete discordance in both children. The input and release hashes, frozen active trees and retired shadows preserve the observations behind the decision. [Ledger contract](STUDY_API.md) · [Study registration](PROTOCOL.md)
