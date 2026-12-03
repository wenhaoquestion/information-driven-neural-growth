# Python 3.12 source compatibility checkpoint

All 14 retained Python sources, including both test files, parse with `ast.parse(..., feature_version=(3, 12))`. Source API inspection found no Python 3.14-only API. The used `Popen` keywords, temporary-file options, dataclass options and pathlib calls match the installed Python 3.12 standard-library source signatures recorded in the companion JSON. The `follow_symlinks=False` calls are on `os.DirEntry`, not newer pathlib variants. Exception `add_note` is available before 3.12.

The coordinator's existing probe confirms the proposed `.venv` Python 3.12.14 with NumPy 2.3.5; it was not repeated. R2's independently accepted failure record remains a failed initialization with zero executed methods. It supplies closure evidence, not a test pass.

This is a syntax/API source checkpoint. No target import, compiler, test, NumPy operation, model/data read or process diagnostic was run. Changed runtime-binding sources will receive the later narrow delta review; this checkpoint grants no execution permission and does not prove that the fixed fault suite will complete.
