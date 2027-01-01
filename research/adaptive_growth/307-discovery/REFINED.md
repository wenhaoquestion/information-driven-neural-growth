# Second seal · use the existing reference on a change

Keep the entire [first rule](RULE.md), including every message
and every register. At request two only, at each odd output
receiving 11 as its second word, estimate V₁ by the value in
[odd.json](odd.json) keyed by fields 2,3,5 concatenated in
order. These are Z₁, the proxy for Z₀ and the proxy for V₀.
The proxy for Z₀ is zero on a change in the receiver's own
sign at one. The proxy for V₀ is zero on a change at Z then.
The [posterior calculation](refine.py) uses the three independent
initial signs and their first transitions. A change in Z at two
has constant probability given any row, so it does not alter
these weights. Use exactly the same rules on both orders.
