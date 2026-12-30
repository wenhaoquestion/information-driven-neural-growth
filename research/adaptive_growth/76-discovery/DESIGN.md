# Reserved schedules before direct scoring

[Protocol](PROTOCOL.md) · [Machine-readable slots](rules.json)

Use the first target cycle in numerical order, with no edit unless
specified. Label sites modulo six. A slot [t,h,i] belongs to request
t in 0–3, round h in 1–2, on the arc from i to i+1. Listed slots add
one bit each. No unlisted extras. All registers start empty.

* **Plain.** No storage. Send local signs then forward first receptions.
* **Switch.** Pay 6 to move from the first cycle to the second. Run
  plain on it.
* **Full.** Equip every site. At t=0 run plain. On subsequent requests
  send the fresh local sign and the previous request's sign from two
  sites upstream. Forward the entire first reception in round two.
  After each request retain both fresh receptions, in the order of
  arrival. Each is one bit in the site's paid register. Ignore unused
  slots. This deterministic schedule uses no sample metadata.
* **Late first and late second.** Use full through t=2. At t=3 each
  site sends only its stored sign from two sites upstream in round one.
  In round two forward that component of the first reception. Each even
  site additionally sends its fresh sign, in round one for late first or
  round two for late second. The additional fresh bit is not forwarded.
  Test all eight choices of round across the three even sites.
* Predict by the newest sign of each source actually available locally,
  including old stored signs. A source's coefficient is half the posterior
  probability that it contributes, times (3/4) to its sample age.
  An absent source contributes zero. All identities and ages are fixed
  by the schedule. Apply the same rule on every log.

The full and shortened schedules are candidates for the opposing logs
on the first initial cycle. Plain serves favorable logs. Also check
switching on 111. The optimized comparison may use a different retention
program on a shared log. Do not treat these witnesses as an exhaustive
menu. Compare against all causal codes. No outcomes used for selection.
