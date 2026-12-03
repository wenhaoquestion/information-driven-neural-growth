"""Bind the fresh Broadway period to the sealed Round 25 numerical worker."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'round_25/evaluation'))
import public_worker as native

SITE = 'broadway_2019'
native.SITES = {SITE: (2017, 'nb', 'sb', 17516, 17540)}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    parser.add_argument('--expectations', type=Path)
    args = parser.parse_args()
    if args.expectations:
        native.prices(SITE, args.source, args.output_dir, json.loads(args.expectations.read_bytes()))
    else:
        native.operational(SITE, args.source, args.output_dir)
