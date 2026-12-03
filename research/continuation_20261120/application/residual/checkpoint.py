"""Portable JSON snapshots for the residual tree, FTRL and global offset forecast."""
import json
import os
import tempfile
from pathlib import Path

import numpy as np

from residual_tree import Node, ResidualTree


def save_state(path, tree, ftrl, global_weights, last_stamp, last_count):
    nodes = []
    for node in tree.nodes:
        arrays = {k: None if getattr(node, k) is None else getattr(node, k).tolist()
                  for k in ("incoming", "counts", "shadows")}
        nodes.append(dict(depth=node.depth, feature=node.feature, children=node.children, **arrays))
    state = {"version": 1, "last_stamp": last_stamp.isoformat(), "last_count": last_count,
             "ftrl": [[tag, vals] for tag, vals in ftrl.state.items()], "ftrl_work": ftrl.work,
             "global_offset_log_weights": global_weights.tolist(),
             "tree": {k: getattr(tree, k) for k in ("features", "alpha", "min_branch", "max_leaves",
                                                    "seen", "edge_updates", "side_updates", "events")}}
    state["tree"]["nodes"] = nodes
    path = Path(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as writer:
        tmp = Path(writer.name)
        try:
            json.dump(state, writer, separators=(",", ":"), allow_nan=False)
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def load_state(path, ftrl_class):
    """Return (tree, ftrl, global_weights, last_timestamp_iso, last_rental_count)."""
    state = json.loads(Path(path).read_text())
    if state["version"] != 1:
        raise ValueError("Unknown snapshot version")
    ftrl = ftrl_class()
    ftrl.state = {tuple(tag): tuple(vals) for tag, vals in state["ftrl"]}
    ftrl.work = state["ftrl_work"]
    conf = state["tree"]
    tree = ResidualTree(conf["features"], conf["alpha"], conf["min_branch"], conf["max_leaves"])
    tree.nodes = []
    for obj in conf["nodes"]:
        node = Node(obj["depth"], tree.features, None)
        node.feature, node.children = obj["feature"], obj["children"]
        for name in ("incoming", "counts", "shadows"):
            if obj[name] is None:
                setattr(node, name, None)
            else:
                setattr(node, name, np.array(obj[name], dtype=int if name == "counts" else float))
        tree.nodes.append(node)
    for name in ("seen", "edge_updates", "side_updates", "events"):
        setattr(tree, name, conf[name])
    return tree, ftrl, np.array(state["global_offset_log_weights"]), state["last_stamp"], state["last_count"]
