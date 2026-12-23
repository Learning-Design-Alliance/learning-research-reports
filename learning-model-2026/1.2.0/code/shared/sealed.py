"""The sealed set, in one place: which keys are sealed, how to drop them, and how to find a sealed value in text.

Purpose (inference stance (iv), approved by David 4 Dec 2026; R1112): no choice that shaped the model (a fit, a band
used for fitting, a selection of targets, rows or candidates) may depend on a held-out target. Reading a sealed value is
forbidden because that makes the purpose checkable; an exposure is judged by the choices it could influence (each
sealed.json `exposures` record lists them under `could_influence: [{choice, ledger, verdict}]`, verdict one of
"could not steer", "could steer", "did not steer", "did steer"). David, 4 Dec: an exposure only matters if it changes
a decision.

Why the rule is code (David, 4 Dec 2026): protection of sealed values had rested on instructions in agent briefs, and failed three times.
R1034: single-run base values of 50 sealed targets were quoted in LearnerSim's PREREGISTRATION.md and read by the main
session. M1_neither_q2: a sealed key's base value went into LearnerSim's public fast-tier reference (PR #393). R1075: a
held-out-refit agent printed sealed.json and saw M3_wrong_switch's band. So the rule is now code, used by four gates
(out/sealed-gates/README.md): the pre-commit scan (.githooks/pre-commit), the PreToolUse guard
(.claude/hooks/sealed-guard.py), redaction at write time in every search runner but stage 5's, and the audit.

What is protected, for every sealed key (search/split.py's docstring defines "sealed"): (A) any value the simulator
produced for it, and (B) its band or target value. Key NAMES are not secret.

The sealed set (keys()) is read from studies/simulation/whole-model/search/sealed.json, and nowhere else:
  sealed + stage2e.sealed + sealed_by_decision (each key and its group) + sealed_statistics, minus unsealed;
  families (sealed_families): a prefix, so every key starting with it is sealed (P10_, M1_neither_q2, Z3_increase_cv).
If sealed.json cannot be read, every call raises (fail closed): nothing here ever treats "unknown" as "not sealed".
Aliases (shared/sealed_aliases.txt): other names for a sealed key's estimand (DC-IL for IL1_d1), sealed names while
their key is sealed, with - or _ suffixes (DC-IL-30, DC-IL_lo). keys() and export-names list the keys alone.

scan(text) -> [(line, key)] flags a sealed key name within WINDOW characters of a number on the same line, or on the
next line when nothing but punctuation follows the name (a YAML or JSON value on its own line). A number is a decimal
(0.24, .24, -1.5), a number with an exponent, a percentage, or an integer written directly as the key's value
("KEY": 3, KEY=3). Version strings (1.1.0), identifiers (R1034, P10, v7k) and dates are not numbers. A line of names with
no number is never a hit. A JSON or YAML file is also read as a structure: a sealed key whose value holds a number, or
a record ({"key": sealed name, ...}, or a rival target {"mechanism": m, "rival": r, ...} naming RV:m:r) with a number in
any field but the ones naming it (a rival's prediction in its `statistic` text counts), is a hit wherever the number sits.
Nothing here prints a matched value: scan reports line numbers and key NAMES; render() replaces the key with SEALED and
every number with N.

    python3 shared/sealed.py scan <paths...> [--render]    # path:line: key (and the redacted line with --render)
    python3 shared/sealed.py redact <path>                 # parsed whole: JSON/YAML/NDJSON with sealed records dropped;
                                                           # any other file (Markdown, code, prose): every number masked
    python3 shared/sealed.py redact <path> --key-lines-only  # opt-out for a file known to be safe: numbers masked only
                                                           # on lines naming a sealed key or alias, the next line, and
                                                           # fenced blocks naming one (never relaxes JSON/YAML/registered)
    python3 shared/sealed.py redact [-]                    # stdin: JSON redacted as a structure, other text has every
                                                           # number masked; grep output from a registered file refused
    python3 shared/sealed.py check-staged                  # the pre-commit gate (index content, not the work tree)
    python3 shared/sealed.py keys                          # the sealed names (names only)
    python3 shared/sealed.py export-names [--date D]       # LearnerSim's checks/sealed-keys.json (plaintext names)
    python3 shared/sealed.py arrive <source-id> --by A     # log the next arrival; prints its assignment (sealed/fitting)
    python3 shared/sealed.py reuse <set> --question Q --by A  # log a read of a spent set; refused once 6 a year are used
    python3 shared/sealed.py split <dataset> --seed N --ids F --by A [--unit learner] [--frac 0.5]
                                                           # register a split: seed and id-list hashes, never the ids
    (arrive, reuse and split write search/sealed-ledger.json; [--date YYYY-MM-DD] on each)
    python3 shared/sealed.py selftest                      # synthetic keys and values only; exit 1 on a failure
    python3 shared/sealed.py overlap --sources F [--files A,B] --names-only  # does a held-out record (default
                                                           # search/sealed-bands.json; --files: registered JSON) cite one
                                                           # of F's sources? Prints, per source, "no overlap" or the
                                                           # site and held-out key name of each hit, never a value

Tests: shared/test_sealed.py (every planted-leak test of the four gates).
"""
from __future__ import annotations

import fnmatch
import hashlib
import gzip
import json
import os
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEALED_JSON = ROOT / "studies/simulation/whole-model/search/sealed.json"
PACKAGED_JSON = ROOT / "SEALED.json"   # a release code package's names-only copy of the set (package_code.py)
ALLOW_FILE = ROOT / "shared/sealed_allow.txt"
PATHS_FILE = ROOT / "shared/sealed_paths.txt"
ALIAS_FILE = ROOT / "shared/sealed_aliases.txt"  # other names for a sealed key's estimand (DC-IL for IL1_d1)
WINDOW = 80
# Fields that name the row a record describes ({"key": "P3_d10", "lo": ..}).
RECORD_FIELDS = ("key", "name", "target", "id", "row", "stat", "statistic", "k")
# A rival-target record names its sealed key in two fields: {"mechanism": m, "rival": r, "value": .., "proposed_band": ..,
# "band_basis": .., "prediction": ..} is the record of RV:m:r (search/targets/t07-t10, rival_targets.json, rivals.json,
# stage2e_worklist*.json). Until 4 Dec 2026 no field held the composed name, so neither scan nor redact saw these.
RIVAL_FIELDS = (("mechanism", "rival"),)
# A rival record that configures the simulator is not a target: a setting ({"mechanism", "rival", "setting", ..} in
# space.json) or a setting's range ({"mechanism", "rival", "name": <setting>, "low", "high"} in a wave's unit design).
# Their numbers are inputs, and write-time redaction must not drop them from a unit file. In a target record, the
# fields that only say how the rival is switched on carry no prediction either.
RIVAL_CONFIG_MARKS = ("setting", "settings", "setting_ranges")
RIVAL_CONFIG_FIELDS = {"on_setting", "settable", "hook", "switch_text", "setting_basis", "overrides_continuous"}
# Structured files: parsed and redacted as structures, never masked line by line.
STRUCTURED = (".json", ".json.gz", ".ndjson", ".jsonl", ".ndjson.gz", ".yaml", ".yml")
# Run outputs: a unit, shard or result file may not hold a sealed key at all, value or not.
RUN_OUTPUT_GLOBS = ("**/units/*.json", "**/units/*.err", "**/sealed/*.json", "**/*-shards/**", "**/shard-*/*.json",
                    "**/shards/*.json", "**/*.units.json", "**/*-units.json.gz", "**/results/*.json", "**/runs/*.json",
                    "**/runs/*.json.gz", "**/s4w*/*.json", "**/patterns-v*.json", "**/sc-*.json")
STAGE5_ENV = "SEALED_STAGE5_READER"
KEY_LINES_ONLY = "--key-lines-only"  # redact's opt-out: mask numbers only near sealed names (a file known to be safe)


class SealedError(RuntimeError):
    """sealed.json could not be read: every caller must refuse rather than guess."""


# ------------------------------------------------------------------------------------------------------------ the set
_FORCE: str | None = None  # an in-process test's fixture (check_staged(sealed_json=...)); never set from outside


def _source() -> Path:
    if _FORCE:
        return Path(_FORCE)
    # A test fixture may stand in for sealed.json, only when SEALED_TEST=1 as well (the pre-commit hook unsets both).
    if os.environ.get("SEALED_TEST") == "1" and os.environ.get("SEALED_JSON"):
        return Path(os.environ["SEALED_JSON"])
    # In a release's code package (board/package_code.py) there is no sealed.json: the build writes the names alone to
    # code/SEALED.json, which this copy, at code/shared/sealed.py, reads. With neither file, _load raises (fail closed).
    if not SEALED_JSON.exists() and PACKAGED_JSON.exists():
        return PACKAGED_JSON
    return SEALED_JSON


@lru_cache(maxsize=4)
def _load(path: str) -> tuple[frozenset, tuple]:
    try:
        sj = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        raise SealedError(f"cannot read the sealed set ({path}): {type(e).__name__}") from None
    if not isinstance(sj.get("sealed"), list):
        raise SealedError(f"{path} has no `sealed` list")
    names = set(sj["sealed"]) | set((sj.get("stage2e") or {}).get("sealed", []))
    for r in sj.get("sealed_by_decision", []):
        names.add(r["key"])
        names.update(r.get("group", []))
    names.update(r["key"] if isinstance(r, dict) else r for r in sj.get("sealed_statistics", []))
    fams = tuple(r["prefix"] if isinstance(r, dict) else r for r in sj.get("sealed_families", []))
    names -= {u["key"] if isinstance(u, dict) else u for u in sj.get("unsealed", [])}
    return frozenset(names), fams


def keys() -> frozenset:
    """Every sealed key name (exact), families excluded."""
    return _load(str(_source()))[0]


def families() -> tuple:
    """Sealed prefixes: every key starting with one is sealed."""
    return _load(str(_source()))[1]


def _alias_source() -> Path:
    if os.environ.get("SEALED_TEST") == "1" and os.environ.get("SEALED_ALIASES"):
        return Path(os.environ["SEALED_ALIASES"])
    return ALIAS_FILE


@lru_cache(maxsize=4)
def _load_aliases(path: str, ks: frozenset, fams: tuple) -> tuple:
    """(alias, key) pairs from shared/sealed_aliases.txt whose key is sealed now; an alias of an unsealed key is inert."""
    p = Path(path)
    if not p.exists():
        return ()
    out = []
    for n, line in enumerate(p.read_text().splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = re.split(r"\t+|\s{2,}", s, maxsplit=2)
        if len(parts) < 3 or not parts[2].strip():
            raise SealedError(f"{p.name}:{n}: an alias entry is `alias  key  reason`")
        a, k = parts[0], parts[1]
        if k in ks or any(k.startswith(f) for f in fams):
            out.append((a, k))
    return tuple(out)


def aliases() -> tuple:
    """(alias, sealed key) pairs: other names for a sealed key's estimand. An alias also covers names built on it with
    - or _ (DC-IL-30, DC-IL_lo). Why (4 Dec 2026): design-contrast's README printed DC-IL's value and interval, which
    is IL1_d1's estimand, and redact passed it because no line named IL1_d1."""
    return _load_aliases(str(_alias_source()), keys(), families())


def _alias_hit(n: str) -> bool:
    return any(n == a or n.startswith((a + "-", a + "_")) for a, _ in aliases())


def is_sealed(name) -> bool:
    if not isinstance(name, str):
        return False
    n = name.strip().strip("\"'`")
    return n in keys() or any(n.startswith(f) for f in families()) or _alias_hit(n)


def assert_none_sealed(names, what: str = "keep list") -> list:
    """For keep_list(): raise if any name is sealed (names only are printed). Returns the list unchanged."""
    bad = sorted({k for k in names if is_sealed(k)})
    if bad:
        raise AssertionError(f"a sealed key is in the {what}: {bad}")
    return list(names)


# ------------------------------------------------------------------------------------------------------------ redact
def record_names(d) -> tuple[list, set]:
    """(sealed names a record names, the fields that name them). A record names a sealed key through one of
    RECORD_FIELDS ({"key": sealed, ..}) or, for a rival target, through mechanism + rival (RV:<mechanism>:<rival>)."""
    if not isinstance(d, dict):
        return [], set()
    names, fields = [], set()
    for f in RECORD_FIELDS:
        if is_sealed(d.get(f)):
            names.append(d[f].strip().strip("\"'`"))
            fields.add(f)
    for mf, rf in RIVAL_FIELDS:
        m, r = d.get(mf), d.get(rf)
        if not (isinstance(m, str) and isinstance(r, str) and is_sealed(f"RV:{m.strip()}:{r.strip()}")):
            continue
        if any(k in d for k in RIVAL_CONFIG_MARKS) or (isinstance(d.get("name"), str) and not is_sealed(d["name"])):
            continue  # a setting of the rival, not its target
        names.append(f"RV:{m.strip()}:{r.strip()}")
        fields.update((mf, rf), RIVAL_CONFIG_FIELDS)
    return names, fields


def _record_sealed(d) -> bool:
    return bool(record_names(d)[0])


def _record_hit(d) -> list:
    """The sealed names of a record holding a number in any field but the ones that name it, at any depth (a rival's
    prediction in its `statistic` text counts: w4_stage2e.json, 4 Dec 2026)."""
    names, fields = record_names(d)
    if names and any(_has_number(v) for k, v in d.items() if k not in fields):
        return names
    return []


def _pair_sealed(x) -> bool:
    return isinstance(x, (list, tuple)) and len(x) >= 2 and is_sealed(x[0]) and any(_has_number(v) for v in x[1:])


def _key_sealed(k, v) -> bool:
    """A dict key that is a sealed name, or a compound key naming one ("space_v7f|AT1_d") whose value holds a number
    (discrimination-v2's z table: the scanner saw these and redact() kept them until 4 Dec 2026)."""
    return isinstance(k, str) and (is_sealed(k) or (bool(name_rx().search(k)) and _has_number(v)))


def redact(obj):
    """A copy of obj with every sealed key dropped: dict entries keyed by a sealed name (or a compound key naming one,
    with a number in its value), records ({"key": sealed, ..}) in lists or as dict values, and [name, value] pairs
    whose name is sealed. Lists of bare names are kept (names are not secret)."""
    if isinstance(obj, dict):
        return {k: redact(v) for k, v in obj.items()
                if not _key_sealed(k, v) and not _record_sealed(v) and not _pair_sealed(v)}
    if isinstance(obj, (list, tuple)):
        out = [redact(x) for x in obj if not _record_sealed(x) and not _pair_sealed(x)]
        return out if isinstance(obj, list) else tuple(out)
    if isinstance(obj, str) and len(obj) > 4 and scan(obj):
        return mask_text(obj)  # free text inside a structure (a note, a "what"): names kept, numbers by them masked
    return obj


def redacted_dumps(obj, **kw) -> str:
    """json.dumps of redact(obj): what every non-stage-5 runner writes."""
    return json.dumps(redact(obj), **kw)


def stage5_reader() -> str | None:
    return os.environ.get(STAGE5_ENV) or None


# ------------------------------------------------------------------------------------------------------------ scan
NUM = re.compile(r"(?<![\w.])[-+\u2212]?(?:\d+\.\d+(?:[eE][-+]?\d+)?|\.\d+(?:[eE][-+]?\d+)?|\d+[eE][-+]?\d+|\d+(?:\.\d+)?%)"
                 r"(?![\w%/]|\.\d)")  # not a DOI prefix (10.1103/...)
INT_VALUE = re.compile(r"^[\"'`]?\s*[:=]\s*[\[(]?\s*[-+]?\d+(?![\w.])")
TAIL_ONLY_PUNCT = re.compile(r"^[\s\"'`:=,\[\]{}()|>-]*[:=\[{(][\s\"'`:=,\[\]{}()|>-]*$")  # opens a value


@lru_cache(maxsize=4)
def _name_rx(ks: frozenset, fams: tuple, als: tuple = ()) -> re.Pattern:
    alts = [re.escape(k) for k in sorted(ks, key=len, reverse=True)] + [re.escape(f) + r"[\w]*" for f in fams] + \
        [re.escape(a) + r"(?:[-_][\w-]*)?" for a, _ in sorted(als, key=lambda x: len(x[0]), reverse=True)]
    if not alts:
        return re.compile(r"(?!x)x")
    return re.compile(r"(?<![\w])(?:" + "|".join(alts) + r")(?![\w])")


def name_rx() -> re.Pattern:
    """Every sealed name: the keys, the families (as prefixes) and the aliases (with - or _ suffixes)."""
    return _name_rx(keys(), families(), aliases())


def _versionish(line: str, m: re.Match) -> bool:
    return bool(re.match(r"\d+\.\d+\.\d+", line[m.start():].lstrip("-+")))


def _numbers(line: str) -> list:
    return [m for m in NUM.finditer(line) if not _versionish(line, m)]


SENTENCE = re.compile(r"[.!?;]\)?\s+(?=[A-Z(\"'`])")


def scan(text: str) -> list:
    """[(line number, key name)], one per sealed name near a number; never the matched text."""
    rx = name_rx()
    lines = text.splitlines()
    hits = []
    for i, line in enumerate(lines):
        if not rx.search(line):
            continue
        nums = _numbers(line)
        for m in rx.finditer(line):
            # a number in an earlier sentence does not count ("... beta (.31). The agent saw M3_wrong_switch ..."):
            # a ledger note naming a sealed key after an unrelated figure was refused (4 Dec). A number AFTER the key
            # counts across a sentence break, since "KEY band. Lower edge 0.12" is a leak.
            def _near(n):
                if n.start() >= m.start() and n.end() <= m.end():
                    return True
                if n.start() >= m.end():
                    return n.start() - m.end() <= WINDOW
                return m.start() - n.end() <= WINDOW and not SENTENCE.search(line, n.end(), m.start() + 1)
            near = any(_near(n) for n in nums)
            if not near and INT_VALUE.match(line[m.end():]):
                near = True
            if not near and TAIL_ONLY_PUNCT.match(line[m.end():]) and i + 1 < len(lines):
                nxt = lines[i + 1]
                near = any(n.start() <= WINDOW for n in _numbers(nxt)) or bool(
                    re.match(r"^\s*[-+]?\d+\s*[,\]}]?\s*$", nxt))
            if near:
                hits.append((i + 1, m.group(0)))
    return sorted(set(hits))


def _has_number(x) -> bool:
    if isinstance(x, bool):
        return False
    if isinstance(x, (int, float)):
        return True
    if isinstance(x, str):
        return bool(_numbers(x))
    if isinstance(x, dict):
        return any(_has_number(v) for v in x.values())
    if isinstance(x, (list, tuple)):
        return any(_has_number(v) for v in x)
    return False


def _struct_names(obj, out: set):
    """Sealed names whose value (or record) holds a number, anywhere in a parsed JSON/YAML object."""
    if isinstance(obj, dict):
        out.update(_record_hit(obj))
        for k, v in obj.items():
            if isinstance(k, str) and is_sealed(k) and _has_number(v):
                out.add(k)
            _struct_names(v, out)
    elif isinstance(obj, (list, tuple)):
        if _pair_sealed(obj) and any(_has_number(v) for v in obj[1:]):
            out.add(obj[0])
        for v in obj:
            _struct_names(v, out)


def _parse(text: str, name: str):
    low = name.lower()
    try:
        if low.endswith((".json", ".json.gz")):
            return [json.loads(text)]
        if low.endswith((".ndjson", ".jsonl", ".ndjson.gz")):
            return [json.loads(l) for l in text.splitlines() if l.strip()]
        if low.endswith((".yaml", ".yml")):
            import yaml
            return list(yaml.safe_load_all(text))
    except Exception:
        return None
    return None


def struct_names(text: str, name: str) -> set:
    """Sealed names the structural reading finds in a JSON/YAML/NDJSON file (empty for other files). A structural hit
    may span lines (a record's key line and its number lines differ), so no line range of such a file is safe."""
    found: set = set()
    for o in _parse(text, name) or []:
        _struct_names(o, found)
    return found


def scan_text(text: str, name: str = "") -> list:
    """scan() plus, for JSON/YAML, the structural reading: a structural hit with no line hit is placed on the first
    line naming the key (line 0 when the name never appears literally, e.g. an escaped string)."""
    hits = set(scan(text))
    objs = _parse(text, name)
    if objs:
        found = set()
        for o in objs:
            _struct_names(o, found)
        have = {k for _, k in hits}
        lines = text.splitlines()
        for k in found - have:
            ln = next((i + 1 for i, l in enumerate(lines) if k in l), 0)
            hits.add((ln, k))
    return sorted(hits)


def decode(data: bytes, name: str = "") -> str | None:
    """Text of a file's bytes (gunzipped for .gz); None for binary."""
    if name.endswith(".gz") or data[:2] == b"\x1f\x8b":
        try:
            data = gzip.decompress(data)
        except OSError:
            return None
    if b"\x00" in data[:8192]:
        return None
    return data.decode("utf-8", errors="replace")


def scan_path(path) -> list:
    p = Path(path)
    t = decode(p.read_bytes(), p.name)
    return [] if t is None else scan_text(t, p.name)


def names_in(text: str) -> set:
    """Every sealed name mentioned at all (for run outputs, which may hold none)."""
    return set(name_rx().findall(text))


def render(line: str) -> str:
    """The redacted rendering used to classify a hit: the key as SEALED, every digit run as N."""
    return re.sub(r"\d+", "N", name_rx().sub("SEALED", line))


def mask_text(text: str) -> str:
    """Text with every number masked on every line naming a sealed key and on the line after it. Reading fails closed:
    scan()'s nearness rules (the window, the sentence break) keep the commit gate from refusing prose, but a reader
    must not see a value they let through. world.py's row-101 comment named IL1_d1 and held its value and band more
    than WINDOW characters away; redact printed them (4 Dec, R1101)."""
    lines = text.splitlines(keepends=True)
    rx = name_rx()
    hit = {ln - 1 for ln, _ in scan(text)} | {i for i, l in enumerate(lines) if rx.search(l)}
    for i in sorted(hit):
        for j in (i, i + 1):
            if j < len(lines):
                lines[j] = ANY_NUM.sub("N", lines[j]) if j == i else re.sub(
                    r"(?<![\w])[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", "N", lines[j])
    return "".join(lines)


ANY_NUM = re.compile(r"(?<![A-Za-z_])[-+\u2212]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?%?")
GREP_SEP = re.compile(r"[:-]\d+[:-]|:")


def line_files(line: str, cwd: str = ".", exists: bool = True) -> list:
    """The file a grep-style output line comes from (path:12:, path-12-, or path: without -n). A path may hold - and :,
    so every separator is tried; with exists, only a prefix that is a file counts (without, any registered prefix)."""
    out = []
    for m in GREP_SEP.finditer(line[:4096]):
        cand = line[:m.start()]
        if not cand or cand.endswith(" ") or "\0" in cand:
            continue
        a = os.path.normpath(cand if os.path.isabs(cand) else os.path.join(cwd, cand))
        if (os.path.isfile(a) if exists else is_registered(a)):
            out.append(a)
            break
    return out


class Refused(RuntimeError):
    """redact will not print this input (it cannot be attributed, or it comes from a registered location)."""


def mask_all_numbers(text: str) -> str:
    """Every number masked (identifiers such as R1034 or FK1_d keep their digits). The fail-closed rendering."""
    return ANY_NUM.sub("N", text)


def mask_fenced(text: str) -> str:
    """mask_text, and every number masked inside a fenced block (```) that names a sealed key: a JSON or YAML record
    pasted into prose has its key line and its number lines apart."""
    out, block, opened = [], [], False
    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith("```"):
            if opened:
                body = "".join(block)
                out.append(mask_all_numbers(body) if name_rx().search(body) else body)
                block = []
            opened = not opened
            out.append(line)
        elif opened:
            block.append(line)
        else:
            out.append(line)
    body = "".join(block)
    out.append(mask_all_numbers(body) if name_rx().search(body) else body)
    return mask_text("".join(out))


def _structured_out(objs, name: str) -> str:
    if name.lower().endswith((".ndjson", ".jsonl", ".ndjson.gz")) or len(objs) > 1:
        return "".join(json.dumps(redact(o), default=str) + "\n" for o in objs)
    # default=str: a YAML date (or any scalar JSON has no type for) is written as its text, not a crash
    return json.dumps(redact(objs[0]), indent=1, default=str) + "\n"


def redact_text(text: str, name: str = "", registered: bool = False, key_lines_only: bool = False) -> str:
    """A file's content with sealed values gone. Structured files (JSON, YAML, NDJSON) are parsed and re-serialised
    through redact(), which drops every record naming a sealed key, so every number in it goes, at any depth. A
    structured file that does not parse, and a registered location that is not structured (patterns.py's built-in
    bands sit on lines that never name their key), have every number masked. Any other text (Markdown, code, prose)
    has every number masked too, by default: a file can speak of a sealed quantity under another name or none
    (4 Dec 2026: design-contrast's README printed DC-IL's value, IL1_d1's estimand, and an article section printed
    held-out values on lines naming no key; both passed the key-line mask). key_lines_only=True is the opt-out for a
    caller that knows the file is safe or must keep it runnable: numbers are masked only on lines naming a sealed key
    (or an alias), the line after, and fenced blocks naming one (mask_fenced). It never relaxes a structured or
    registered file. No name: stdin, see redact_stdin()."""
    if not name:
        return redact_stdin(text)
    low = name.lower()
    objs = _parse(text, name)
    if objs:
        return _structured_out(objs, name)
    if low.endswith(STRUCTURED) or registered:
        return mask_all_numbers(text)
    return mask_fenced(text) if key_lines_only else mask_all_numbers(text)


def redact_stdin(text: str) -> str:
    """Piped text, which cannot be attributed to one file. JSON or NDJSON is redacted as a structure; anything else has
    every number masked, since a line-by-line mask leaks a multi-line record (4 Dec 2026: a recursive grep piped here
    printed a rival target's source figures, whose lines did not name the key). Grep output whose lines come from a
    registered location is refused outright (raises Refused)."""
    s = text.strip()
    objs = None
    if s[:1] in "[{":
        try:
            objs = [json.loads(s)]
        except ValueError:
            try:
                objs = [json.loads(l) for l in s.splitlines() if l.strip()]
            except ValueError:
                objs = None
    if objs is not None:
        return _structured_out(objs, "stdin.ndjson" if len(objs) > 1 else "stdin.json")
    for line in text.splitlines()[:200000]:
        for f in line_files(line, os.getcwd(), exists=False):
            if is_registered(f):
                raise Refused(f"the input holds lines from {f}, a registered sealed-value location "
                              "(shared/sealed_paths.txt); run `python3 shared/sealed.py redact <file>` on it directly")
    return mask_all_numbers(text)


# ------------------------------------------------------------------------------------------------------------ lists
def _read_list(path: Path) -> list:
    """`glob<TAB or 2+ spaces>reason` lines; # comments. An entry with no reason is refused (fail closed)."""
    out = []
    if not path.exists():
        return out
    for n, line in enumerate(path.read_text().splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = re.split(r"\t+|\s{2,}", s, maxsplit=1)
        if len(parts) < 2 or not parts[1].strip():
            raise SealedError(f"{path.name}:{n}: an entry needs a reason")
        out.append((parts[0], parts[1].strip()))
    return out


def match_glob(path: str, pattern: str) -> bool:
    """fnmatch with ** spanning directories; a pattern without / matches the basename too."""
    p = path.replace("\\", "/")
    rx = re.escape(pattern).replace(r"\*\*/", "(?:.*/)?").replace(r"\*\*", ".*").replace(r"\*", "[^/]*") \
        .replace(r"\?", "[^/]")
    if re.fullmatch(rx, p):
        return True
    return "/" not in pattern and fnmatch.fnmatch(p.rsplit("/", 1)[-1], pattern)


def allowlist() -> list:
    return [(g, r) for g, r in _read_list(ALLOW_FILE) if "#" not in g]


def line_fingerprint(line: str) -> str:
    return hashlib.sha256(line.strip().encode()).hexdigest()[:12]


def drop_allowed_lines(path: str, text: str) -> str:
    """text with each false-positive line allowlisted as `path#KEY#fingerprint` blanked (line count kept). The
    fingerprint is the line's sha256, so any edit to that line ends its exemption."""
    ents = [g.split("#") for g, _ in _read_list(ALLOW_FILE) if g.count("#") == 2]
    ents = [(g, fp) for g, _k, fp in ents if match_glob(path, g) or match_glob(path, "**/" + g)]
    if not ents:
        return text
    fps = {fp for _, fp in ents}
    lines = text.splitlines(keepends=True)
    return "".join("\n" if line_fingerprint(x) in fps else x for x in lines)


def registered_paths() -> list:
    return [g for g, _ in _read_list(PATHS_FILE)]


def _glob_rx(g: str) -> re.Pattern:
    rx = re.escape(g).replace(r"\*\*/", "(?:.*/)?").replace(r"\*\*", ".*").replace(r"\*", "[^/]*").replace(r"\?", "[^/]")
    return re.compile(rx if g.startswith("/") else r"(?:.*/)?" + rx)


@lru_cache(maxsize=1)
def _registered_rx() -> tuple:
    """(one regex over the file globs' last components, [(glob, full regex)], [(directory glob, its prefix regex)]),
    so a tree is walked with one basename match per file."""
    globs = [g for g in registered_paths() if not g.startswith("$")]
    full = [(g, _glob_rx(g)) for g in globs]
    dirs = [(g, _glob_rx(g[:-3])) for g in globs if g.endswith("/**")]
    base = [fnmatch.translate(g.rsplit("/", 1)[-1]) for g in globs if not g.endswith("/**")]
    return re.compile("|".join(f"(?:{b})" for b in base) or r"(?!x)x"), full, dirs


def registered_glob(path: str) -> str | None:
    """The registered glob a path falls under (as given or absolute, a file or anything below a directory glob)."""
    p = os.path.normpath(os.path.abspath(os.path.expanduser(path))).replace("\\", "/")
    _, full, dirs = _registered_rx()
    for cand in {p, path.replace("\\", "/")}:
        for g, rx in full:
            if rx.fullmatch(cand):
                return g
        parts = cand.split("/")
        for i in range(1, len(parts) + 1):
            pre = "/".join(parts[:i])
            for g, rx in dirs:
                if rx.fullmatch(pre):
                    return g
    return None


def is_registered(path: str) -> bool:
    return registered_glob(path) is not None


def registered_under(root: str, limit: int = 400_000) -> list:
    """Registered files at or below root (a file or a directory; a registered directory is returned as itself). Raises
    SealedError past `limit` entries walked, so a caller refuses a tree it could not check. .git is skipped."""
    r = os.path.normpath(os.path.abspath(os.path.expanduser(root)))
    if not os.path.isdir(r):
        return [r] if os.path.exists(r) and is_registered(r) else []
    if is_registered(r):
        return [r]
    base, full, dirs = _registered_rx()
    found, n = [], 0
    for d, ds, fs in os.walk(r):
        keep = []
        for x in ds:
            if x == ".git":
                continue
            sub = os.path.join(d, x)
            if any(rx.fullmatch(sub) for _, rx in dirs):
                found.append(sub)
            else:
                keep.append(x)
        ds[:] = keep
        n += len(fs) + len(ds)
        if n > limit:
            raise SealedError(f"{root} holds over {limit} entries: not checked for registered files")
        for f in fs:
            if base.match(f):
                full_p = os.path.join(d, f)
                if any(rx.fullmatch(full_p) for _, rx in full):
                    found.append(full_p)
    return found


def is_run_output(path: str) -> bool:
    return any(match_glob(path, g) for g in RUN_OUTPUT_GLOBS)


def _signatures(text: str, name: str) -> dict:
    """{(key, what): count}: each line hit by its key and its whole line, each structural hit by its key and the
    canonical JSON of the value or record, so a changed value is a new signature even where the hit count is unchanged."""
    sig: dict = {}
    lines = text.splitlines()
    for ln, k in scan(text):
        s = (k, lines[ln - 1].strip())
        sig[s] = sig.get(s, 0) + 1
    for o in _parse(text, name) or []:
        found: list = []
        _struct_values(o, found)
        for k, v in found:
            s = (k, json.dumps(v, sort_keys=True, default=str))
            sig[s] = sig.get(s, 0) + 1
    return sig


def _struct_values(obj, out: list):
    if isinstance(obj, dict):
        out.extend((r, obj) for r in _record_hit(obj))
        for k, v in obj.items():
            if isinstance(k, str) and is_sealed(k) and _has_number(v):
                out.append((k, v))
            _struct_values(v, out)
    elif isinstance(obj, (list, tuple)):
        if _pair_sealed(obj):
            out.append((obj[0], list(obj)))
        for v in obj:
            _struct_values(v, out)


def judge(path: str, text: str, prev: str | None = None) -> list:
    """The pre-commit verdict for one file: [(line, key, why)] refused, names only. prev is the file's content at HEAD
    (None for a new file). A commit may not ADD a sealed value: every hit's signature (its key and whole line, or its
    key and the canonical JSON of the value) must already be in prev, so a new hit or a changed value is refused while
    an edit elsewhere in a file holding old hits is not (the hits already on main are listed in
    studies/simulation/whole-model/out/sealed-gates/AUDIT.md and are cleaned by a decision, not by this gate). A run
    output may not hold a sealed name at all."""
    if any(match_glob(path, g) for g, _ in allowlist()):
        return []
    if is_run_output(path):
        return [(0, k, "a run output holds a sealed key") for k in sorted(names_in(text))]
    text = drop_allowed_lines(path, text)
    now = _signatures(text, path)
    was = _signatures(drop_allowed_lines(path, prev), path) if prev else {}
    new_keys = {k for (k, w), n in now.items() if n > was.get((k, w), 0)}
    if not new_keys:
        return []
    # report the lines that carry a NEW signature, not every line naming the key (an old hit is not the problem)
    new_sigs = {s for s, n in now.items() if n > was.get(s, 0)}
    tl = text.splitlines()
    out = sorted({(ln, k, "a sealed key beside a number that HEAD does not have") for ln, k in scan(text)
                  if (k, tl[ln - 1].strip()) in new_sigs})
    line_keys = {k for _, k, _ in out}
    first = {}
    for ln, k in scan_text(text, path):
        first.setdefault(k, ln)
    out += [(first.get(k, 0), k, "a sealed key's value in the structure that HEAD does not have")
            for k in sorted(new_keys - line_keys)]
    return out


def check_staged(sealed_json: str | None = None) -> int:
    """Run judge() on the staged (index) content of every added, copied, modified or renamed file. The environment
    cannot point it at another sealed set (SEALED_JSON is dropped); only an in-process test passes sealed_json."""
    global _FORCE
    for v in ("SEALED_JSON", "SEALED_TEST"):
        os.environ.pop(v, None)
    _FORCE = sealed_json
    _load.cache_clear()
    st = subprocess.run(["git", "diff", "--cached", "--name-status", "-z", "-M", "--diff-filter=ACMR"],
                        capture_output=True, check=True).stdout.decode().split("\0")
    refused, i = 0, 0
    while i < len(st) - 1:
        code = st[i]
        if code[:1] in "RC":
            old_p, p, i = st[i + 1], st[i + 2], i + 3
        else:
            old_p, p, i = st[i + 1], st[i + 1], i + 2
        text = decode(subprocess.run(["git", "show", f":{p}"], capture_output=True).stdout, p)
        if text is None:
            continue
        prev = None
        if code[:1] != "A":
            r = subprocess.run(["git", "show", f"HEAD:{old_p}"], capture_output=True)
            prev = decode(r.stdout, old_p) if r.returncode == 0 else None
        for ln, k, why in judge(p, text, prev):
            print(f"  REFUSED  {p}:{ln}: {k} ({why})", file=sys.stderr)
            refused += 1
    if refused:
        print(f"pre-commit: commit refused: {refused} sealed-value hit(s) in staged files (names and lines only above). "
              "Drop the sealed keys (shared/sealed.py redact), or, for stage-5 machinery or a fixture with fake keys, "
              "add a glob with its reason to shared/sealed_allow.txt.", file=sys.stderr)
    _FORCE = None
    _load.cache_clear()
    return 1 if refused else 0


# ------------------------------------------------------------------------------------------------------------ export
EXPORT_ABOUT = ("Held-out statistics (sealed): held out from every fitting decision and scored only at the programme's "
                "stage 5. A name here may be read; its value or band never enters this repository outside the band "
                "registry (checks/sealed_keys.py, tools/check_sealed_values.py, D0047). Families are name prefixes: "
                "every key starting with one is sealed. Exported from the research programme's sealed set; a new set "
                "replaces this file.")


def export_names(date: str | None = None) -> str:
    """LearnerSim's checks/sealed-keys.json (D0047, PR #402): the sealed set in plaintext, names and family prefixes
    only, sorted, indent 1, trailing newline. Byte-identical to #402's file when the set is unchanged."""
    import datetime
    return json.dumps({"about": EXPORT_ABOUT, "exported": date or datetime.date.today().isoformat(),
                       "names": sorted(keys()), "families": sorted(families())}, indent=1) + "\n"


# ------------------------------------------------------------------------------------------------- arrivals, reuse, split
# The testing-after-stage-5 protocol (out/release-next/TESTING-AFTER-STAGE5.md, R1088) keeps three records beside
# sealed.json, in their own file (search/sealed-ledger.json) so that no command here rewrites the sealed set: the
# arrival log (a published finding goes to the sealed or the fitting set by its arrival number, alternating and starting
# with sealed: odd sealed, even fitting), the reuse ledger (a spent sealed set is re-read at most REUSE_BUDGET times a
# calendar year; each read is logged with its question and left unanswered here: answering goes through the thresholded
# mechanism of a later stage-N scorer, which fills `answer` and may raise `cost`), and the registered splits (the seed
# and the sha256 of the id list, never the ids). Nothing in the file is a value or a band: a write that scan() flags is
# refused, so a question carrying a sealed value never lands.
LEDGER_JSON = ROOT / "studies/simulation/whole-model/search/sealed-ledger.json"
REUSE_BUDGET = 6
SPLIT_UNITS = ("learner", "class", "school")
LEDGER_ABOUT = ("Arrival log, reuse ledger and registered splits for testing after stage 5 "
                "(out/release-next/TESTING-AFTER-STAGE5.md, R1088). Written only by shared/sealed.py arrive, reuse "
                "and split. Holds no sealed value or band.")


class LedgerRefused(Refused):
    """A request the protocol does not allow; nothing was written."""


def _ledger_path() -> Path:
    if os.environ.get("SEALED_TEST") == "1" and os.environ.get("SEALED_LEDGER"):
        return Path(os.environ["SEALED_LEDGER"])
    return LEDGER_JSON


def load_ledger(path: Path | None = None) -> dict:
    p = path or _ledger_path()
    if not p.exists():
        return {"about": LEDGER_ABOUT, "arrivals": [], "reuse": {"budget_per_year": REUSE_BUDGET, "sets": {}},
                "splits": []}
    try:
        d = json.loads(p.read_text())
    except (OSError, ValueError) as e:
        raise SealedError(f"cannot read the sealed ledger ({p}): {type(e).__name__}") from None
    for k in ("arrivals", "reuse", "splits"):
        if k not in d:
            raise SealedError(f"{p} has no `{k}`")
    return d


def _save_ledger(d: dict, path: Path | None = None):
    p = path or _ledger_path()
    text = json.dumps(d, indent=1, ensure_ascii=False) + "\n"
    if scan_text(text, p.name):
        raise LedgerRefused("the ledger would hold a sealed value; nothing written")
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(text)
    tmp.replace(p)


def _today(date: str | None) -> str:
    import datetime
    if date:
        try:
            datetime.date.fromisoformat(date)
        except ValueError:
            raise LedgerRefused(f"not a date: {date!r} (YYYY-MM-DD)") from None
        return date
    return datetime.date.today().isoformat()


def arrive(source: str, by: str, date: str | None = None, path: Path | None = None) -> dict:
    """Append the next arrival and return it. A source already logged returns its first arrival unchanged."""
    if not source.strip() or not by.strip():
        raise LedgerRefused("arrive needs a source id and --by <assigning agent>")
    d = load_ledger(path)
    for a in d["arrivals"]:
        if a["source"] == source:
            return dict(a, already_logged=True)
    n = len(d["arrivals"]) + 1
    a = {"n": n, "date": _today(date), "source": source, "assignment": "sealed" if n % 2 else "fitting",
         "rule": "alternation, first sealed", "assigned_by": by}
    d["arrivals"].append(a)
    _save_ledger(d, path)
    return a


def reuse(set_id: str, question: str, by: str, date: str | None = None, path: Path | None = None) -> dict:
    """Log one read of a spent sealed set against its yearly budget, unanswered. Refused once the year's budget is
    spent (reads' `cost` summed: a scorer may charge a disagreeing read more), or if the question carries a sealed
    value."""
    if not set_id.strip() or not question.strip() or not by.strip():
        raise LedgerRefused("reuse needs a set id, --question and --by")
    if scan(question):
        raise LedgerRefused("the question names a sealed key beside a number; ask it without the value")
    day = _today(date)
    d = load_ledger(path)
    budget = d["reuse"].get("budget_per_year", REUSE_BUDGET)
    reads = d["reuse"]["sets"].get(set_id, {}).get("reads", [])
    year = day[:4]
    used = sum(r.get("cost", 1) for r in reads if r["date"][:4] == year)
    if used + 1 > budget:
        raise LedgerRefused(f"set {set_id}: the {year} budget is spent ({used} of {budget}); the set becomes "
                            "fitting material")
    r = {"read": len(reads) + 1, "date": day, "question": question, "by": by, "cost": 1, "answer": None,
         "answered_by": None}
    d["reuse"]["sets"].setdefault(set_id, {"reads": []})["reads"].append(r)
    _save_ledger(d, path)
    return dict(r, set=set_id, used=used + 1, budget=budget)


def _id_hash(ids) -> str:
    return hashlib.sha256("\n".join(ids).encode()).hexdigest()


def split_ids(ids, seed: int, frac: float = 0.5) -> tuple[list, list]:
    """(sealed, fitting): the unique ids ranked by sha256(f"{seed}\\0{id}"), the first round(n * frac) sealed.
    Deterministic from the seed and the id set, so a registered seed and hash reproduce and check the split."""
    u = sorted(set(ids))
    ranked = sorted(u, key=lambda i: hashlib.sha256(f"{seed}\0{i}".encode()).hexdigest())
    k = round(len(u) * frac)
    return sorted(ranked[:k]), sorted(ranked[k:])


def split(dataset: str, seed: int, ids, by: str, unit: str = "learner", frac: float = 0.5,
          date: str | None = None, path: Path | None = None) -> dict:
    """Register a split of a dataset by `unit` (the unit treatment was assigned to): the seed, the counts and the sha256
    of the sorted unique id list and of each half. The ids are never written. A dataset is split once: the same ids,
    seed, unit and fraction again return the registration; anything else is refused."""
    if unit not in SPLIT_UNITS:
        raise LedgerRefused(f"unit must be one of {SPLIT_UNITS}")
    if not 0 < frac < 1:
        raise LedgerRefused("frac must be between 0 and 1")
    u = sorted({str(i).strip() for i in ids if str(i).strip()})
    if len(u) < 2:
        raise LedgerRefused("a split needs at least two ids")
    sealed_half, fitting_half = split_ids(u, seed, frac)
    rec = {"dataset": dataset, "date": _today(date), "unit": unit, "seed": int(seed), "frac_sealed": frac,
           "method": "shared/sealed.py split_ids: unique ids ranked by sha256(seed NUL id), first round(n*frac) sealed",
           "n_units": len(u), "n_sealed": len(sealed_half), "n_fitting": len(fitting_half),
           "ids_sha256": _id_hash(u), "sealed_ids_sha256": _id_hash(sealed_half),
           "fitting_ids_sha256": _id_hash(fitting_half), "registered_by": by}
    d = load_ledger(path)
    for r in d["splits"]:
        if r["dataset"] == dataset:
            if (r["seed"], r["ids_sha256"], r["unit"], r["frac_sealed"]) == (rec["seed"], rec["ids_sha256"], unit, frac):
                return dict(r, already_registered=True)
            raise LedgerRefused(f"{dataset} is already split (registered {r['date']}); a dataset is split once")
    d["splits"].append(rec)
    _save_ledger(d, path)
    return rec


# ------------------------------------------------------------------------------------------------------------ selftest
def selftest() -> int:
    """Synthetic keys and values only (a temporary sealed.json), so nothing real is read or printed."""
    import tempfile
    fails = []

    def want(name, got, exp):
        if got != exp:
            fails.append(f"{name}: got {got!r}, want {exp!r}")

    with tempfile.TemporaryDirectory() as td:
        fake = Path(td) / "sealed.json"
        fake.write_text(json.dumps({"sealed": ["FK1_d", "FK2_share"], "stage2e": {"sealed": ["RV:fake:rival"]},
                                    "sealed_by_decision": [{"key": "FK3_sw", "group": ["FK3_hub", "FK3_sw"]}],
                                    "sealed_statistics": [{"key": "FKS_r", "reason": "x"}],
                                    "sealed_families": [{"prefix": "FKF_", "reason": "x"}],
                                    "unsealed": [{"key": "FK9_gone"}]}))
        fake_al = Path(td) / "aliases.txt"
        fake_al.write_text("# synthetic\nFKA  FK1_d  same estimand\nFKZ  FK9_gone  its key is unsealed: inert\n")
        old = {v: os.environ.get(v) for v in ("SEALED_JSON", "SEALED_TEST", "SEALED_ALIASES")}
        os.environ.update(SEALED_JSON=str(fake), SEALED_TEST="1", SEALED_ALIASES=str(fake_al))
        _load_aliases.cache_clear()
        try:
            want("is_sealed exact", is_sealed("FK1_d"), True)
            want("is_sealed family", is_sealed("FKF_spurt"), True)
            want("is_sealed group", is_sealed("FK3_hub"), True)
            want("is_sealed stat", is_sealed("FKS_r"), True)
            want("not sealed (suffix)", is_sealed("FK1_d_se"), False)
            want("not sealed (other)", is_sealed("FIT_r"), False)
            want("json line", [k for _, k in scan('  "FK1_d": 0.4213,')], ["FK1_d"])
            want("leading dot", [k for _, k in scan("band [.05, .50] for FK3_sw")], ["FK3_sw"])
            want("int value", [k for _, k in scan('"FK2_share": 3,')], ["FK2_share"])
            want("next line", [k for _, k in scan("FK1_d:\n  band: [0.1, 0.4]\n")], ["FK1_d"])
            want("key list", scan('  "FK1_d",\n  "FK2_share",\n  "FIT_r": 0.5'), [])
            want("names prose", scan("FK1_d and FK2_share are sealed (R1034, 50 targets, 2026-12-04)"), [])
            want("version", scan("FK1_d added in 1.1.0"), [])
            want("far away", scan("FK1_d" + " " * 120 + "0.5"), [])
            want("rival", [k for _, k in scan("RV:fake:rival band 0.2 to 0.6")], ["RV:fake:rival"])
            want("struct", scan_text('{"FK1_d": {"lo":\n\n\n 0.1}}', "x.json") != [], True)
            want("record", [k for _, k in scan_text('[{"key": "FK2_share",\n"note": "x",\n"lo": 1}]', "x.json")],
                 ["FK2_share"])
            r = redact({"FK1_d": 0.4, "FIT_r": 0.5, "rows": [{"key": "FK2_share", "lo": 1}, {"key": "FIT_r", "lo": 2}],
                        "FKF_x": 1, "pairs": [["FK1_d", 0.3], ["FIT_r", 0.2]], "names": ["FK1_d", "FIT_r"]})
            want("redact", r, {"FIT_r": 0.5, "rows": [{"key": "FIT_r", "lo": 2}], "pairs": [["FIT_r", 0.2]],
                               "names": ["FK1_d", "FIT_r"]})
            rv = [{"mechanism": "fake", "rival": "rival", "source": "x",
                   "band_basis": "CI 0.2 to 0.6", "value": "0.4"}]
            want("rival record (mechanism + rival)", [k for _, k in scan_text(json.dumps(rv, indent=1), "t.json")],
                 ["RV:fake:rival"])
            want("rival prediction in statistic text", bool(scan_text(json.dumps(
                {"rows": [{"key": "RV:fake:rival", "statistic": "predicts 0.42"}]}, indent=1), "w.json")), True)
            want("rival record dropped by redact", redact(rv), [])
            st = {"mechanism": "fake", "rival": "rival", "name": "gain", "low": 0.1, "high": 0.9}
            want("rival setting kept", (redact([st]), scan_text(json.dumps(st), "u.json")), ([st], []))
            want("stdin text: every number masked", redact_stdin("a:3:  \"lo\": 0.11\n"), "a:N:  \"lo\": N\n")
            want("stdin JSON: structural", json.loads(redact_stdin(json.dumps(rv))), [])
            want("registered prose: every number masked", "0.5" in redact_text("x = 0.5\n", "patterns.py", True), False)
            want("render", render('"FK1_d": 0.42'), '"SEALED": N.N')
            want("mask", "0.42" in mask_text('"FK1_d": 0.42\n'), False)
            want("run output", is_run_output("studies/x/search/out/w3-shards/14/w3p001.json"), True)
            # aliases: another name for a sealed key's estimand (DC-IL for IL1_d1, 4 Dec 2026)
            want("alias sealed", [is_sealed(n) for n in ("FKA", "FKA-30", "FKA_lo", "FKAX", "xFKA", "FKZ")],
                 [True, True, True, False, False, False])
            want("alias line scanned", [k for _, k in scan("contrast FKA reads 0.4213 [0.1101, 0.6202]")], ["FKA"])
            al = "## Interleaving\nFKA-30: d = 0.4213, 95% CI [0.1101, 0.6202]\n"
            want("alias line masked even with the opt-out", any(v in redact_text(al, "README.md", key_lines_only=True)
                                                                 for v in ("4213", "1101", "6202")), False)
            want("alias dropped structurally", redact({"contrasts": {"FKA": {"d": 0.4}, "FKA-30": {"d": 0.5},
                                                                     "FIT_r": {"d": 0.6}},
                                                       "verdicts": [{"name": "FKA", "lo": 0.1}, {"name": "FIT", "lo": 1}],
                                                       "range": {"FKA_lo": 0.1, "FIT_lo": 0.2}}),
                 {"contrasts": {"FIT_r": {"d": 0.6}}, "verdicts": [{"name": "FIT", "lo": 1}], "range": {"FIT_lo": 0.2}})
            # a line naming no key, in an unregistered Markdown file: every number masked by default
            nk = "The held-out reading was 0.4213 (SE .0512), 12% above the band; see R1034 and FK7_x.\n"
            out = redact_text(nk, "article.md")
            want("no-key line in unregistered Markdown: numbers masked",
                 (any(v in out for v in ("4213", "0512", "12%")), "FK7_x" in out), (False, True))
            want("no-key line in code: numbers masked", "0.4213" in redact_text("x = 0.4213\n", "w.py"), False)
            # the opt-out keeps numbers away from sealed names, and still masks a key line and the line after it
            safe = "fit row FIT_r: 0.4213\nFK1_d band\n  [0.1101, 0.6202]\nlater 0.7707\n"
            out = redact_text(safe, "notes.md", key_lines_only=True)
            want("opt-out keeps a safe number", ("0.4213" in out, "0.7707" in out), (True, True))
            want("opt-out still masks a key's lines", any(v in out for v in ("1101", "6202")), False)
            want("opt-out never relaxes a registered file",
                 "0.4213" in redact_text("x = 0.4213\n", "patterns.py", True, key_lines_only=True), False)
            f = Path(td) / "free.md"
            f.write_text(nk)
            import contextlib
            import io
            for args, exp in ((["redact", str(f)], False), (["redact", str(f), KEY_LINES_ONLY], True)):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = _cli(args)
                want(f"cli {' '.join(a for a in args if a.startswith('-')) or 'default'}",
                     (rc, "0.4213" in buf.getvalue()), (0, exp))
            try:
                assert_none_sealed(["FIT_r", "FKF_a"])
                fails.append("assert_none_sealed did not raise")
            except AssertionError:
                pass
            fake.write_text("{")
            _load.cache_clear()
            _load_aliases.cache_clear()
            try:
                is_sealed("FK1_d")
                fails.append("a broken sealed.json did not raise (fail closed)")
            except SealedError:
                pass
        finally:
            for v, x in old.items():
                os.environ.pop(v, None) if x is None else os.environ.__setitem__(v, x)
            _load.cache_clear()
            _load_aliases.cache_clear()
    for f in fails:
        print("  FAIL ", f)
    print(f"sealed.py selftest: {len(fails)} failure(s)")
    return 1 if fails else 0


# The overlap check (David, 11 Dec 2026: "Yes, add the overlap check and run it"). Wave 7's transport rule takes a
# public c only from sources no held-out record uses, and the screen agents could run (key names, the redacted registry)
# cannot see the withheld fields of LearnerSim's private file (D0068). This reads that file inside the guard and prints
# only, for each source, whether any string in a held-out entry carries its DOI, its first author's surname with its
# year, or the surname alone (a weak hit, reported for a person to judge). The matched text is never printed: a hit
# names the site and the held-out key, which are public names (keys()). Missing file or bad input: refuse (exit 2).
SEALED_BANDS = ROOT / "studies/simulation/whole-model/search/sealed-bands.json"


def _fold(t: str) -> str:
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c)).lower()


def _strings(obj, names=()):
    """(sealed names of the enclosing records and dict keys, text) for every string, keys included."""
    if isinstance(obj, dict):
        here = names + tuple(record_names(obj)[0]) + tuple(k for k in obj if isinstance(k, str) and is_sealed(k))
        for k, v in obj.items():
            yield here, str(k)
            yield from _strings(v, here + ((k,) if isinstance(k, str) and is_sealed(k) else ()))
    elif isinstance(obj, (list, tuple)):
        if len(obj) >= 2 and isinstance(obj[0], str) and is_sealed(obj[0]):
            names = names + (obj[0],)
        for v in obj:
            yield from _strings(v, names)
    elif isinstance(obj, str):
        yield names, obj


def _overlap_units(path: Path) -> dict:
    """{site: body}: sealed-bands.json by its sites, any other registered JSON file as one site named by its path."""
    data = json.loads(Path(path).read_text())
    if Path(path).name == "sealed-bands.json":
        sites = data.get("sites") if isinstance(data, dict) else None
        if not isinstance(sites, dict) or not sites:
            raise SealedError(f"{path} has no `sites`: refusing to report no overlap")
        return sites
    return {str(Path(path).relative_to(ROOT)) if Path(path).is_absolute() and ROOT in Path(path).parents
            else str(path): data}


def overlap(sources: list, files=(SEALED_BANDS,)) -> dict:
    """{source key: [(strength, site, held-out names)]}, an empty list meaning no overlap; "_coverage" holds counts."""
    sites = {}
    for f in files:
        sites.update(_overlap_units(f))
    texts = [(n, _fold(t), site) for site, body in sites.items() for n, t in _strings(body)]
    out = {}
    for src in sources:
        doi = _fold(src.get("doi") or "")
        rx = re.compile(r"\b" + re.escape(_fold(src["surname"])) + r"\b")
        years = [str(y) for y in ([src["year"]] + list(src.get("other_years", [])))]
        hits = set()
        for n, t, site in texts:
            strength = ("doi" if doi and doi in t else
                        "author-year" if rx.search(t) and any(y in t for y in years) else
                        "author" if rx.search(t) else None)
            if strength:
                hits.add((strength, site, ", ".join(sorted(set(n))) or "(no held-out name on the record)"))
        out[src["key"]] = sorted(hits)
    # the positive control: a "no overlap" means something only if the files carry references at all
    out["_coverage"] = {"strings": len(texts), "doi_like": sum(bool(re.search(r"10\.\d{4,}/", t)) for _, t, _ in texts),
                        "author_year_like": sum(bool(re.search(r"(et al|&|\band\b)[^\n]{0,40}\b(19|20)\d{2}\b", t))
                                                for _, t, _ in texts)}
    return out


def _overlap_cli(rest: list) -> int:
    if "--names-only" not in rest:
        print("overlap prints names only; pass --names-only to confirm", file=sys.stderr)
        return 2
    try:
        sources = json.loads(Path(_opt(rest, "--sources")).read_text())
        files = [Path(f) for f in _opt(rest, "--files", str(SEALED_BANDS)).split(",")]
        for f in files:  # registered sealed locations only, and only JSON: this is not a general reader
            if not f.exists() or f.suffix != ".json" or not any(f.resolve().match(g.lstrip("*/")) or f.resolve().match(g) for g in registered_paths() if not g.startswith("$")):
                raise SealedError(f"{f} is not an existing registered sealed JSON file")
        res = overlap(sources, files)
    except (OSError, ValueError, KeyError, TypeError, SealedError, LedgerRefused) as e:
        print(f"overlap refused: {type(e).__name__}: {str(e)[:200]}", file=sys.stderr)
        return 2
    n = 0
    for k in [s["key"] for s in sources]:
        if res[k]:
            n += 1
            for strength, site, key in res[k]:
                print(f"{k}: OVERLAP ({strength}) at {site}, held-out key {key}")
        else:
            print(f"{k}: no overlap")
    c = res["_coverage"]
    print(f"coverage: {c['strings']} strings scanned, {c['doi_like']} carry a DOI, {c['author_year_like']} an author-year"
          " citation (counts only)")
    print(f"overlap: {n} of {len(sources)} sources cited by a held-out entry")
    return 1 if n else 0


def _opt(rest: list, flag: str, default=None):
    if flag in rest:
        i = rest.index(flag)
        if i + 1 >= len(rest):
            raise LedgerRefused(f"{flag} needs a value")
        return rest[i + 1]
    return default


def _ledger_cli(cmd: str, rest: list) -> int:
    pos = [a for i, a in enumerate(rest) if not a.startswith("--") and (i == 0 or not rest[i - 1].startswith("--"))]
    try:
        if len(pos) != 1:
            raise LedgerRefused(f"{cmd} takes one id")
        by, date = _opt(rest, "--by", ""), _opt(rest, "--date")
        if cmd == "arrive":
            out = arrive(pos[0], by, date)
        elif cmd == "reuse":
            out = reuse(pos[0], _opt(rest, "--question", ""), by, date)
        else:
            seed, idf = _opt(rest, "--seed"), _opt(rest, "--ids")
            if seed is None or idf is None:
                raise LedgerRefused("split needs --seed N and --ids <file, one id per line>")
            ids = Path(idf).read_text().splitlines()
            out = split(pos[0], int(seed), ids, by, _opt(rest, "--unit", "learner"),
                        float(_opt(rest, "--frac", "0.5")), date)
    except (LedgerRefused, SealedError, OSError, ValueError) as e:
        print(f"sealed.py {cmd}: refused: {e}", file=sys.stderr)
        return 2
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


def _cli(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "selftest":
        return selftest()
    if cmd == "overlap":
        return _overlap_cli(rest)
    if cmd == "keys":
        print("\n".join(sorted(keys())))
        print("families: " + ", ".join(families()))
        return 0
    if cmd == "check-staged":
        return check_staged()
    if cmd in ("arrive", "reuse", "split"):
        return _ledger_cli(cmd, rest)
    if cmd == "export-names":
        sys.stdout.write(export_names(rest[rest.index("--date") + 1] if "--date" in rest else None))
        return 0
    if cmd == "export-hashes":
        # LearnerSim's checks/sealed-keys.json: the held-out set as salted hashes, so the public repo names no key
        import hashlib
        import secrets
        salt = rest[rest.index("--salt") + 1] if "--salt" in rest else secrets.token_hex(16)
        h = lambda n: hashlib.sha256((salt + "\0" + n).encode()).hexdigest()  # noqa: E731
        out = {"about": "Held-out statistics, as sha256(salt NUL name); families are name prefixes. Values never "
                        "appear in this repository: see checks/sealed_keys.py.",
               "salt": salt, "names": sorted(h(k) for k in keys()), "families": sorted(h(f) for f in families())}
        sys.stdout.write(json.dumps(out, indent=1) + "\n")
        return 0
    if cmd == "redact":
        # Fail closed: nothing is printed unless the whole input was redacted.
        key_lines_only = KEY_LINES_ONLY in rest
        rest = [a for a in rest if a != KEY_LINES_ONLY]
        src = rest[0] if rest and rest[0] != "-" else None
        try:
            if src:
                if len(rest) > 1:
                    raise Refused("redact takes one file")
                p = Path(src)
                if not p.is_file():
                    raise Refused(f"{src} is not a file (redact reads one file, parsed whole)")
                t = decode(p.read_bytes(), src)
                if t is None:
                    raise Refused(f"{src} is not text")
                out = redact_text(t, p.name, registered=is_registered(src), key_lines_only=key_lines_only)
            else:
                out = redact_stdin(sys.stdin.read())
        except (Refused, SealedError) as e:
            print(f"sealed.py redact: refused: {e}", file=sys.stderr)
            return 2
        sys.stdout.write(out)
        return 0
    if cmd == "scan":
        show = "--render" in rest
        paths = [p for p in rest if not p.startswith("--")]
        n = 0
        for p in paths:
            files = [p] if Path(p).is_file() else [str(f) for f in Path(p).rglob("*") if f.is_file()]
            for f in files:
                try:
                    data = Path(f).read_bytes()
                except OSError:
                    continue
                t = decode(data, f)
                if t is None:
                    continue
                t = drop_allowed_lines(f, t)
                lines = t.splitlines()
                for ln, k in scan_text(t, f):
                    n += 1
                    extra = f"\t{render(lines[ln - 1])[:300]}" if show and 0 < ln <= len(lines) else ""
                    print(f"{f}:{ln}: {k}{extra}")
        print(f"{n} hit(s)", file=sys.stderr)
        return 1 if n else 0
    print(f"unknown command {cmd!r}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(_cli(sys.argv[1:]))
