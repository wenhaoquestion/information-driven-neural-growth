# Price the actions on each log

[The prior reduction](../212-discovery/REDUCTION.md) still excludes
all other starts because they lose even with free communication.
Normalize to 012345. Write T,H for the optimal costs of retention at
counts two and three with a device (movement included, fee excluded),
and t,h for their narrow counterparts. Let C = 5199/784 and

    K = 3/16 + (7(495/784)+9(63/16))/32
    L(a,b) = K + (9a+7b)/32.

The available constant even program and the narrow exclusion give
H < C < h. Only log 111 admits a competitive edit. With leasing take
a = min(t,x+T) in both classes. Use b = min(h,x+H) for fixed and
min(C,x+H) for editable. On the other four logs of counts zero and
one, both classes can decline and attain the free communication floor.
Leasing on a switch cannot improve on C. Thus leasing eliminates
the edit gain precisely through price C-H, inclusive. The full
saving is 7/32 times min(h-C, max(0,x-(C-H))).

For upfront purchase use the common bought bill x+L(T,H) against
L(t,h) and L(t,C) respectively. Its equality cutoff is
(9(t-T)+7(C-H))/32. Put s=t-T, b=C-H. The purchase cutoff exceeds
the lease cutoff exactly when 9s>25b. Both classes weakly prefer
leasing. Neither monotonicity of the edit gain across contracts nor
the inequality 9s>25b follows from that fact.

Test these formulas against the enumerated ordered-log problem,
including accepted but unused capacity and the decline option.
Preserve the distinction between the sealed finite family and
unrestricted optima.
