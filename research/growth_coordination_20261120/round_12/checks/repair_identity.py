"""Exact suffix attribution for correction replacements with a common issued base."""
import math


def attribute(loss_by_block, served, permanent):
    if not (len(loss_by_block) == len(served) == len(permanent)):
        raise ValueError("block lengths differ")
    physical = [i for i in range(1, len(served)) if served[i] != served[i-1]]
    if physical:
        first = physical[0]
        assert served[:first+1] == permanent[:first+1]
        assert all(x == served[first] for x in permanent[first:])
    else:
        assert served == permanent
    events = []
    for pos, start in enumerate(physical[1:], start=2):
        old, new = served[start-1], served[start]
        end = physical[pos] if pos < len(physical) else len(served)
        differences = [block[new]-block[old] for block in loss_by_block[start:]]
        events.append(dict(start=start, old=old, new=new, suffix=math.fsum(differences),
                           until_next=math.fsum(differences[:end-start])))
    primary = math.fsum(block[a]-block[b] for block,a,b in zip(loss_by_block,served,permanent,strict=True))
    assert math.isclose(primary,math.fsum(e["suffix"] for e in events),rel_tol=1e-11,abs_tol=1e-9)
    return primary, events


def check():
    # Different valid-hour counts, including one wholly missing block and a
    # final change with no labels. Entries 0/1/2/3 are empty, A, B and C.
    values = [
        [(1, 3, 2, 5), (4, 4, 2, 1)], [(2, 1, 3, 4)], [],
        [(1, 5, 2, 9), (3, 2, 1, 1)], [(1, 1, 8, 6)], [(4, 8, 6, 3)], []
    ]
    blocks = [[sum(row[j] for row in rows) for j in range(4)] for rows in values]
    observed, events = attribute(blocks,[0,1,1,2,2,0,3],[0,1,1,1,1,1,1])
    assert observed == -1 and [e["suffix"] for e in events] == [1,-2,0]
    assert [e["until_next"] for e in events] == [3,-2,0]
    assert attribute(blocks,[0]*7,[0]*7) == (0,[])
    print("Checked three later changes, one missing block and zero terminal exposure.")


if __name__ == "__main__":
    check()
