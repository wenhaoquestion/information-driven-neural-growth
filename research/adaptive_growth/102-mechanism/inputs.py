"""Read only study 90 files pinned in the protocol."""
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTROL = HERE.parent/'90-mechanism'


def verify():
    table = (HERE/'PROTOCOL.md').read_text()
    for name in ('PROTOCOL.md', 'paper.pdf', 'cells.csv', 'cells.py',
                 'bills.json', 'decisions.txt'):
        digest = sha256((CONTROL/name).read_bytes()).hexdigest()
        assert f'../90-mechanism/{name}) | {digest} |' in table


if __name__ == '__main__':
    verify()
    print('Six study 90 inputs matched')
