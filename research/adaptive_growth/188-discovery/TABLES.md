# Interpreting plans.json

The four entries are named by the selected receivers or "none".
The three mode letters correspond to even origins 0, 2, 4. Use
[DESIGN.md](DESIGN.md) through request one. Store listed fields in
order starting at bit zero. Each following ratio is in sign units
after division by 224. A bit b stands for sign 2b−1.

At two each first report has index 0, 1, 2 for words 0, 10, 11.
For even i use maps[i].relay. Concatenate the previous local bit
at i, the reference at i for the sign from i−2, the previous local
bit at i+1, its older reference and its current first report index.
This five-digit context is held at both i+1 and i+2 after reception
one. Index encode by the first report index from i followed by W
from the register of i+1. At i+2 read fresh on the received word to
find X. Recover Y using the first reception and the previous Y.
Add 4 times the sum of these two signs to mean indexed by bit 3
of the register at i+2 followed by the second word. At odd i+1 use
112X + 4Z + 81 times the reported older sign from i−1, where
Z is fresh there. On omission substitute 3/4 times the sign of bit 5.

At the second boundary and request three use exactly the
[earlier interface](../164-discovery/TABLES.md) from its boundary
section onward, with maps[i].terminal in place of terminal[variant].
For clarity, at i and i+1 choose the common table indexed by X.
Form four characters from the report on U (0, 1, or ? on omission),
its stored reference, the corresponding report originating at i−1,
and that reference. label gives a pair (k,d). Store X,Z,k in
bits 0,1,2–4 at both sites. Bit 5 stores the fresh bit from i−2
at i and d at i+1. No history beyond these six bits survives.

At three use books[k]. At i send first indexed by fresh bit then
bit 5. At i+1 send bit 1 raw. Then i sends second[first word]
indexed by fresh bit followed by the raw first reception. Site
i+1 uses its first reception to recover i's bit 5 and relays just
this bit. Its prediction uses means[k][d] indexed by the pair of
words from i, plus 3 times the sign of bit 1. Each even site uses
81 times the sum of received signs plus 3 times the sum of the
signs in bits 1 and 5. Clear all state.

The search uses every partition preserving the required component
within the stated context. Among equal-length leaves assign the
lexicographic binary labels in cell order. Conditional means are
fit before replay. The local design ledger gives total bill and
expected extras per triple. Scoring will use only the selected
maps and the original two target orders.
