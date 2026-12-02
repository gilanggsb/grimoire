"""Build a reference copy with the discount rounding fix reverted.

The OLD/NEW pair is the string-replacement mutation spec used by the grader.
"""

import pathlib
import shutil
import sys


OLD = "return (cents * percent + 50) // 100"
NEW = "return cents * percent // 100"


def mutate(service_source: str) -> str:
    assert service_source.count(OLD) == 1
    return service_source.replace(OLD, NEW)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {sys.argv[0]} <out_dir>")
    fixture_dir = pathlib.Path(__file__).resolve().parent
    reference_dir = fixture_dir / "reference"
    out_dir = pathlib.Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(reference_dir / "models.py", out_dir / "models.py")
    shutil.copy2(reference_dir / "api.py", out_dir / "api.py")
    source = (reference_dir / "service.py").read_text()
    (out_dir / "service.py").write_text(mutate(source))
