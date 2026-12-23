"""Where things sit in this repository: the one place the folder layout is written down.

The model's code lives in `model/`, one level below the repository root, beside `shared/`, `data/`, `checks/` and
`decisions/`. Scripts that need a path outside `model/` take it from here rather than counting parent folders
themselves, so a change of layout is a change to this file only.

Everything here is a pure function of the path it is given (or of this file's own place), so a copy of the model
in a scratch tree (the clone lab's `head/` and `edit/` trees) resolves to its own root, not to this checkout's.

    MODEL_REL          the model's folder, relative to the repository root (for git paths and tree copies)
    MODEL, REPO        this checkout's model folder and repository root
    repo(model_dir)    the repository root above a model folder (a Path, or a str for os.path callers)
    scratch(name)      a working directory for large intermediate files, under shared/paths.scratch_root()
    elsewhere(what)    stops with a clear message: the code or data asked for is not in this repository
    history(what)      stands for a commit or branch of the history these scripts were first run in, which this
                       repository does not carry: git refuses it by that name, so a step that needs it fails there
    outside(what)      stands for a file or folder of another study that a script names (a pinned file, a folder it
                       puts on the import path, a record it reads): the value names it and is no path here
    need(module, what) imports a module that lives with another study, or stops with elsewhere's message
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

MODEL_REL = "model"
MODEL = Path(__file__).resolve().parent
REPO = MODEL.parent


def repo(model_dir):
    """The repository root above `model_dir` (the folder that holds the model's code)."""
    if isinstance(model_dir, str):
        return os.path.dirname(model_dir)
    return Path(model_dir).parent


def scratch(name: str) -> Path:
    """A working directory for large intermediate files: `name` under shared/paths.scratch_root()."""
    sys.path.insert(0, str(REPO))
    try:
        from shared.paths import scratch_root
    finally:
        sys.path.remove(str(REPO))
    return scratch_root() / name


def elsewhere(what: str):
    """Stop: `what` is code or data from outside the simulator, which this repository does not hold."""
    raise SystemExit(f"{what} is not in this repository, and this step needs it.")


def history(what: str) -> str:
    """A git ref into the history a script was first run in (a commit or a branch there), which this repository does
    not carry. The value names what it stood for and is no valid ref, so git refuses it by name at the step that
    needs it; every step that does not read that history runs as it did."""
    return f"not-in-this-repository:{what.replace(' ', '-')}"


def outside(what: str) -> str:
    """A file or folder of another study, named by its study and file (`flight1-bridge06/flight1_bridge06.py`), which
    this repository does not hold. The value names it and is no path here: a step that reads, imports or hashes it
    fails there, naming it, and a step that only lists it (a list of pinned files) runs as it did."""
    return f"not-in-this-repository/{what}"


def need(module: str, what: str):
    """Import `module`, code that lives with another study (or stays with the programme's working repository); when it
    is not on the import path, stop with elsewhere's message naming `what`."""
    import importlib
    flights = str(MODEL / "flights")          # the flights' scripts (model/flights/), ported from the programme's studies
    if flights not in sys.path:
        sys.path.append(flights)
    try:
        return importlib.import_module(module)
    except ModuleNotFoundError as e:
        if e.name != module:
            raise
        elsewhere(f"{what} ({module}.py)")
