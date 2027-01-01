"""Build two local versions of the pinned path checks, leaving the inputs unchanged."""
from pathlib import Path


def adapt(source, target, stop, changes):
    s = Path('prior/'+source+'.py').read_text()
    assert stop in s
    s = s.split(stop)[0]
    for a, b in changes:
        assert a in s, a
        s = s.replace(a, b)
    Path(target+'.py').write_text(s)


adapt('200-discovery/paths', 'cells', 'def stats(', [])
adapt('200-discovery/audit', 'distance', 'def check_even(', [
    ('import paths\nimport side\nimport detour', ''), ('224**2', '256**2')])
adapt('224-discovery/groups', 'joined', '@cache\ndef block(', [
    ('import paths as p', 'import cells as p\nfrom endpoints import stats3'),
    ('224**2', '256**2'), ('112*t+4*z+81*r', '(t,z,r)'),
    ('4*(x+R[i][0])+81*(r+R[i][1])', '(0,x+R[i][0],r+R[i][1])'),
    ('81*(x+R[i][0])', '(0,0,x+R[i][0])'),
    ('p.stats(', 'stats3('), ("grouping(h, mode == 'lost')", "grouping(h, mode == 'reveal')")])
adapt('224-discovery/verify', 'separate', '@cache\ndef evaluate(', [
    ('import audit as v', 'import distance as v'),
    ('112*t+4*z+81*r', '128*t+20*z+81*r'),
    ('4*(a+x)+81*(b+t)', '20*(a+x)+81*(b+t)'),
    ('if u:\n                    exact +=', 'if False:\n                    exact +=')])
s = Path('separate.py').read_text()
s = s[:s.index('@cache\ndef terminal(')]+s[s.index('@cache\ndef odd('):]
s = s[:s.index('                if False:')]+s[s.index('        idx = support'):]
s = s.replace('elif replace:\n        value += last', 'elif replace:\n        raise AssertionError')
Path('separate.py').write_text(s)
