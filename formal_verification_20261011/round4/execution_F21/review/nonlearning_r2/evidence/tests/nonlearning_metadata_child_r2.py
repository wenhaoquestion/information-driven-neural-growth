"""Nonlearning bounded metadata fixture; no project/data/numerical imports."""
import json
import os
import signal
import sys
import time
mode=sys.argv[1]
if mode not in ('normal','term','ignore_term'):raise SystemExit(2)
if mode=='ignore_term':signal.signal(signal.SIGTERM,signal.SIG_IGN)
print(json.dumps(dict(kind='nonlearning-metadata-child',mode=mode,pid=os.getpid(),pgid=os.getpgrp(),ppid=os.getppid())),flush=True)
if mode!='normal':time.sleep(5)
