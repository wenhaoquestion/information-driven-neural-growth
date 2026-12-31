# Conditioning the purchase correctly

Use the [released start and log reduction](../188-discovery/PLACEMENT.md).
Even a free unlimited channel gives the same lower bounds on all other
starts and actual changes. A known fixed policy declining the device
costs less than 5.004. Normalize to 012345 and write T,H for optimal
retention at counts two and three. With no device write T0,H0 and
with preselected parity p write Tp,Hp. Let C = 5199/784 and

    K = 3/16 + (7(495/784)+9(63/16))/32
    L(t,h) = K + (9t + 7h)/32
    E0 = L(T0,C), F0 = L(T0,H0).

The released zero-port gap is strictly positive. The best editable
option without a device changes only on 111. For a preselected port
at price x = 1/40 minimize against x+L(Tp,Hp) for fixed wiring and
x+L(Tp,min(Hp,C)) for editable, over both parities.

For post-log placement use T(y),H(y) including relocation fees but
excluding the device. A constant even placement is always available
and He < C. Thus **conditional on buying**, fixed and editable have
the same optimum B(y) = x + L(T(y),H(y)). This holds even when only
post-log constant placement is allowed. The option to decline matters.
The two optimal full bills are min(F0,B(y)) and min(E0,B(y)).
The full editing saving is nondecreasing in y and at most the
preselected stationary editing saving. Indeed the latter fixed bill
is at least min(F0,B(y)) and its editable bill is at most E0.
When the mobile editable optimum improves strictly on the stationary
editable optimum, fixed wiring must match it.

At request zero give away plain forwarding. Each first message was a
function of a single sign given the tapes, each second message of two.
Each receiver can simulate the original receptions from both upstream
signs and perform the original write locally. This needs neither a paid
bit nor a change in future views after clearing. Repeat the third
location twice up front. Only six effective positions and at most five
moves remain. Count-zero and count-one logs require no moves.

Enumerate counts of changes r and s on the two remaining log types,
choosing the best schedule separately on each. An identical choice on
each ordered log of equal count suffices by conditional minimization.
Each plan gives a line with slope (9r+7s)/32. Include lines with
r=s=0, which implement post-log constant placement. For either wiring
class use as comparison bill A the best stationary policy including
decline. If the constant post-log bill including decline is strictly
lower, no finite price eliminates this advantage. Otherwise strict
gain occurs precisely below the largest positive intersection of a
positive-slope line with A. Use zero if none. Replacing A by the
post-log constant optimum always gives a finite cutoff for movement
alone. Apply the same calculation to B(y) against E0 for the edit
test, preserving equality at intersections.
