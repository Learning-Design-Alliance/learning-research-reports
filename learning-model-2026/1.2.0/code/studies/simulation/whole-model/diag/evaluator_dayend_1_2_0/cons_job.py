"""
One clone_lab job for run_cons.py, in its own process: `cons_job.py <clone_lab.py> <lab dir> <job file>`.

consolidation/tt_job.py unchanged in substance: clone_lab.job_main refuses a seed outside clone_lab.SPENT, and the
study admits its own registered reading seeds and spares to SPENT in the job's process only. tt_job.py reads them from
the repository's consolidation.py, which has since been amended to new seeds; this reads them from the first
registration as packaged in learning-model-2026 (board/package-sources/consolidation-first-registration.py: 456-465,
spares 466-467), the registration whose reading out/consolidation.json is. LearnerSim is not touched.
"""
import ast
import importlib.util
import sys
from pathlib import Path

REG = Path(__file__).resolve().parents[5] / "board" / "package-sources" / "consolidation-first-registration.py"


def registered_seeds() -> frozenset:
    got = {}
    for node in ast.parse(REG.read_text()).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", None) in (
                "READ_SEEDS", "SPARE_SEEDS"):
            got[node.targets[0].id] = ast.literal_eval(node.value)
    assert set(got) == {"READ_SEEDS", "SPARE_SEEDS"}, got
    return frozenset(got["READ_SEEDS"]) | frozenset(got["SPARE_SEEDS"])


def main(cl_path, lab_dir, job_path):
    sys.path.insert(0, str(Path(cl_path).resolve().parent))
    spec = importlib.util.spec_from_file_location("clone_lab", cl_path)
    CL = importlib.util.module_from_spec(spec)
    sys.modules["clone_lab"] = CL
    spec.loader.exec_module(CL)
    CL.SPENT = frozenset(CL.SPENT) | registered_seeds()
    CL.job_main(Path(lab_dir), Path(job_path))


if __name__ == "__main__":
    main(*sys.argv[1:4])
