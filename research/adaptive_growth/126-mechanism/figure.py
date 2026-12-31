"""Decision boundaries of the implemented policy in the nearest mixed cell."""
from policy import ALPHA, SLOPE

k, beta, alpha = 2/3, float(SLOPE), float(ALPHA)
corner = k+alpha/(k*(2-beta))


def x(b):
    return 40+(b-k)*390


def y(f):
    return 20+f*235


def line(a, b, color, width):
    x0, y0 = a
    x1, y1 = b
    print(rf'\color{{{color}}}\linethickness{{{width}pt}}'
          rf'\qbezier({x0:.3f},{y0:.3f})({(x0+x1)/2:.3f},{(y0+y1)/2:.3f})({x1:.3f},{y1:.3f})')


def label(x, y, value, color='ink'):
    print(rf'\put({x:.3f},{y:.3f}){{\makebox(0,0){{\color{{{color}}}{value}}}}}')


print(r'\begin{picture}(408,202)')
for b in [k, .8, 1., 1.2, 1.4]:
    line((x(b), 20), (x(b), y(k)), 'grid', .45)
    label(x(b), 9, '$2/3$' if b == k else f'{b:.1f}')
for f in [0, .2, .4, .6, k]:
    line((40, y(f)), (x(1.4), y(f)), 'grid', .45)
    label(24, y(f), '$2/3$' if f == k else f'{f:.1f}')
pivot = x(corner), y(2*k-corner)
line((x(k), y(k)), pivot, 'rust', 1.4)
line(pivot, (x(1.4), y(k-(alpha+beta*k*(1.4-k))/(2*k))), 'rust', 1.4)
line((x(corner), y(0)), pivot, 'teal', 1.6)
label(163, 194, r'Smaller posterior magnitude $f$')
label(368, 21, r'Larger $b$')
label(368, 169, r'\textbf{Raise}', 'rust')
label(368, 154, r'$(1,1)$', 'rust')
label(210, 90, r'\textbf{Keep both magnitudes}')
label(210, 74, r'$(1,1/3)$')
label(369, 94, r'\textbf{Lower}', 'teal')
label(369, 78, r'$(1/3,1/3)$', 'teal')
label(369, 62, r'Left strip', 'teal')
for b, f, c in [(.68, .30, 'teal'), (.90, .30, 'ink'), (.90, .62, 'rust')]:
    print(rf'\put({x(b):.3f},{y(f):.3f}){{\color{{{c}}}\circle*{{4}}}}')
print(r'\end{picture}')
