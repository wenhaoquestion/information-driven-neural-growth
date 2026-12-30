"""Generate the witness reachability matrix from the recorded optimum at each budget."""
import json
from pathlib import Path

winners = json.loads(Path(__file__).with_name('layouts.json').read_text())['rows']
orders = [(0, 1, 2, 3, 4, 5), (0, 1, 4, 5, 2, 3)]
first = {}
for r in winners:
    graph = r['witness']
    adjacency = [{v} for v in graph['successors']]
    for u, v in graph['spares']:
        adjacency[u].add(v)
    for u in range(6):
        for v in adjacency[u].union(*(adjacency[k] for k in adjacency[u])):
            first.setdefault((u, v), r['s'])

print(r'\begin{tabular}{c|cccccc}')
print(r'$a\backslash i$ & 0 & 1 & 2 & 3 & 4 & 5 \\ \hline')
for a in range(6):
    cells = [str(a)]
    for i in range(6):
        wanted = any((order.index(i)-order.index(a)) % 6 in (1, 2) for order in orders)
        if wanted:
            s = first[a, i]
            color = ['ink', 'greenwire', 'rust', 'violetwire'][s]
            cells.append(rf'\textcolor{{{color}}}{{\textbf{{{s}}}}}')
        else:
            cells.append(r'\textcolor{black!40}{--}')
    print(' & '.join(cells) + r' \\')
print(r'\end{tabular}')
