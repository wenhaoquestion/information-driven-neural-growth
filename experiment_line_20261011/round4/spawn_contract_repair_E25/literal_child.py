"""Harmless isolated stdlib child; never imports project modules."""
import json
import os
import stat
import sys

fd = int(os.environ["ADAPTER_ATTEMPT_FD"])
fifo = stat.S_ISFIFO(os.fstat(fd).st_mode)
raw = os.read(fd, 4097)
assert len(raw) <= 4096
eof = os.read(fd, 1) == b""
os.close(fd)
handoff = json.loads(raw)
assert os.getcwd() == sys.argv[1]
assert handoff["root"] == sys.argv[1]
assert handoff["parent_pid"] == os.getppid()
assert handoff["nonce"] == "a"*64
print(json.dumps({"marker": "E25 harmless literal child", "cwd": os.getcwd(),
                  "parent_pid": os.getppid(), "pgid": os.getpgrp(),
                  "handoff_root": handoff["root"], "nonce": handoff["nonce"],
                  "fd_is_fifo": fifo, "handoff_eof": eof,
                  "isolated": bool(sys.flags.isolated), "no_site": bool(sys.flags.no_site)},
                 sort_keys=True, separators=(",", ":")), flush=True)
