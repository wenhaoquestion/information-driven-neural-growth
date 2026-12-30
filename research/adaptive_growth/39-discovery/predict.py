"""Generate the complete pre-score panel and its byte-level receipt in a fresh directory."""
import hashlib
import json
import sys
from itertools import product
from pathlib import Path
from struct import pack

ROOT = Path(__file__).resolve().parent
N = 6
V = range(N)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def installed(design):
    return list(enumerate(design['successors'])) + [tuple(x) for x in design['spares']]


def jumps(bit):
    # Physical edges as a block diagram, independent of the enumerator's walks.
    return [(2*b, 2*b+1) for b in range(3)] + [
        (2*b+1, 2*((b+1-2*bit) % 3)) for b in range(3)]


def issue(edges, x, ones):
    packets = [{i: x[i]} for i in V]
    for _ in range(2):
        received = [packet.copy() for packet in packets]
        for a, b in edges:
            received[b].update(packets[a])
        packets = received
    # Posterior numerator in units of 1/28 for each state.
    w1 = (1, 7, 21, 27)[ones]
    row = []
    for i, seen in enumerate(packets):
        block, pos = divmod(i, 2)
        # Position 0 needs both signs of the preceding block. Position 1
        # needs only its last sign, plus the local block's first sign.
        value = 28 * seen.get(2*block, 0) if pos else 0
        for offset, weight in ((-1, 28-w1), (1, w1)):
            prev = (block + offset) % 3
            for r in range(pos, 2):
                value += weight * seen.get(2*prev + r, 0)
        row.append(value)  # denominator 56 includes the two-site average
    return pack('6b', *row)


def main(out):
    data = json.loads((ROOT / 'layouts.json').read_text())
    out.mkdir(parents=True, exist_ok=False)
    entries = [(f's{s}-{j}', installed(g)) for s, group in enumerate(data['winners'])
               for j, g in enumerate(group)]
    entries.append(('editable', None))
    index = []
    panel = out / 'predictions.i8'
    with panel.open('xb') as f:
        for name, edges in entries:
            index.append(dict(name=name, offset=f.tell()))
            for log in product((0, 1), repeat=3):
                # The released controller changes only for three positive readings.
                graph = jumps(int(sum(log) == 3)) if edges is None else edges
                for x in product((-1, 1), repeat=N):
                    f.write(issue(graph, x, sum(log)))
    files = ['PROTOCOL.md', 'search.py', 'layouts.json', 'predict.py']
    receipt = dict(inputs={file: sha(ROOT / file) for file in files},
                   released_results_sha256='2517bd52480c998bcc39028e94642850e4c57925853c5af227c50e0c3ec313a9',
                   encoding='int8 / 56, lexicographic log (0,1)^3, input (-1,1)^6, receiver 0..5',
                   layouts=index, bytes=panel.stat().st_size, sha256=sha(panel))
    (out / 'seal.json').write_text(json.dumps(receipt, indent=2) + '\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
