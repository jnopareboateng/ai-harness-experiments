from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]


def emit_preview(path: Path, label: str, max_lines: int = 40) -> None:
    if not path.exists():
        return
    print(f"=== {label} ===")
    with path.open("r", encoding="utf-8") as handle:
        for index, line in enumerate(handle):
            if index >= max_lines:
                break
            sys.stdout.write(line)
    print()


def run_validation() -> None:
    subprocess.run(
        ["uv", "run", "python", str(ROOT / "scripts" / "agent_harness" / "validate_harness.py")],
        cwd=ROOT,
        check=False,
    )


run_validation()

emit_preview(ROOT / "docs" / "PHASE_STATUS.md", "PHASE STATUS")
emit_preview(ROOT / "memory" / "PROJECT_MEMORY.md", "PROJECT MEMORY")
