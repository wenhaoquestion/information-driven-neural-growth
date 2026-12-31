"""Specialize two pinned verifiers in new files, never in the released tree."""
from pathlib import Path


def adapt(source, name, changes, stop):
    text = Path('prior/'+source).read_text().split(stop)[0]
    assert stop in Path('prior/'+source).read_text()
    for before, after in changes:
        assert before in text, (name, before)
        text = text.replace(before, after)
    Path(name+'.py').write_text(text)


# q = 9/10 gives (common, current, lag) = (40, 4, 27)/80.
# Keep the old rounding scales. Only the square denominator changes.
adapt('200-discovery/paths.py', 'moments', [('224**2', '80**2')], 'def price(')
adapt('200-discovery/audit.py', 'distances',
      [('224**2', '80**2'), ('import paths\nimport side\nimport detour', '')], 'def check_even(')

core = [('112*t+4*z+81*r', '40*t+4*z+27*r'), ('224**2', '80**2'),
        ('81**2', '27**2')]
adapt('224-discovery/groups.py', 'grouped',
      core+[('import paths as p', 'import moments as p'),
            ('81*(r+R[i][1])', '27*(r+R[i][1])'), ('81*(x+R[i][0])', '27*(x+R[i][0])')],
      'def bound(')
adapt('224-discovery/verify.py', 'subsets',
      core+[('import audit as v', 'import distances as v'),
            ('81*(b+t)', '27*(b+t)'), ('81*(a+x)', '27*(a+x)'),
            ('if u:\n                    exact +=', 'if False:\n                    exact +=')],
      'def phase(')
# The optional terminal replacement is unused. Remove its definitions too.
path = Path('subsets.py')
s = path.read_text()
s = s[:s.index('@cache\ndef terminal(')]+s[s.index('@cache\ndef odd('):]
s = s[:s.index('                if False:')]+s[s.index('        idx = support'):]
s = s.replace('elif replace:\n        value += last', 'elif replace:\n        raise AssertionError')
path.write_text(s)
