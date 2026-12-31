"""Score-aware alternative outside Bit. Levels in fifths, scores in hundredths."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'209-mechanism'))
from decode209 import entry, signals


def select(i, a, b):
    """This function, unlike Bit's selector, can read i."""
    assert 1 <= i <= 99
    sign, strong = signals(a,b)
    if 10 <= abs(i-50) <= 19 and not strong:
        return 1 if i>50 else -1
    return sign


def example(i, bit, third, bits):
    """Use one of two tables at each score. No access to a,b here."""
    assert 1 <= i <= 99 and bit in (-1,1)
    s = bit if abs(i-50)<=19 else (1 if i>50 else -1)
    return entry(s,third,bits)
