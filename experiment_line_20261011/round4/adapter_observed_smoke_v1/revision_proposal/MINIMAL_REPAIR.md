# Concrete proposal after the consumed E09 fake failure

The actual worker failed at observer.py's exact environment equality check, before target import, NumPy import, Journal creation or training. The failure consumed R04-E09-FAKE01. The current Stage2 admission must not be issued. Frozen E09 plans, source, admissions and raw evidence remain unchanged.

Independent stdlib-only startup reproduction found two environment additions: LC_CTYPE=C.UTF-8 and __CF_USER_TEXT_ENCODING=0x1F5:0x0:0x0. LC_ALL=C suppresses the locale addition but does not suppress the CoreFoundation value. Actual failed W values were not captured, so these precise extra values are a reproducible explanation, not direct historical evidence.

The minimum prospective repair is to add LC_ALL=C and the explicitly observed __CF_USER_TEXT_ENCODING value to the admitted environment at all three startup boundaries (C, W and Stage2 N), keeping strict equality. Do not whitelist arbitrary unexpected variables or weaken injection checks. The candidate is machine/user-specific and must be checked against the actual runtime/user in any later package. ENVIRONMENT.json records the exact proposal; independent candidate metadata evidence is linked there when complete.

A separate small diagnostic improvement can report bounded missing/unexpected/changed environment key names when equality fails, avoiding arbitrary values. This would have retained the precise actual mismatch without disclosing environment values. It belongs in a new reviewed source package, not in the frozen failed E09 package.

No replacement slot, new admission or target retry is created here. A coordinator must explicitly select a new bounded task. That future task must re-establish fake acceptance before Stage2; this E09 source/environment probe does not itself authorize either execution or scientific claims. No neuron-utility or training numerical result was produced by E09.
