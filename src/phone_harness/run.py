"""The phone-harness CLI: exec Python from stdin with helpers pre-imported."""
import sys
from pathlib import Path

USAGE = """Usage:
  phone-harness <<'PY'
  print(screen_info())
  PY

Commands:
  phone-harness --doctor    diagnose permissions, app, and session state
  phone-harness skill       print the phone-harness skill text
"""


def skill_path():
    """Locate SKILL.md for `phone-harness skill`.

    A checkout keeps the file at the repo root (three levels above this
    module). A wheel install keeps a copy next to this module.
    """
    here = Path(__file__).resolve()
    candidates = [
        here.parents[2] / "SKILL.md",
        here.parent / "SKILL.md",
    ]
    for path in candidates:
        if path.is_file():
            return path
    raise SystemExit(
        "SKILL.md was not found. Use a checkout of this repo, or reinstall "
        "the package so the skill file is included.")


def main():
    args = sys.argv[1:]
    if args and args[0] in {"-h", "--help"}:
        print(USAGE)
        return
    if args and args[0] in {"--doctor", "doctor"}:
        from .admin import run_doctor
        sys.exit(run_doctor())
    if args and args[0] == "skill":
        print(skill_path().read_text(encoding="utf-8"), end="")
        return
    if args or sys.stdin.isatty():
        sys.exit(USAGE)
    if sys.platform != "darwin":
        sys.exit(
            "phone-harness actions require macOS Sequoia+ with iPhone "
            f"Mirroring.\nThis host is {sys.platform}. Run --doctor "
            "or scripts/doctor.ps1. Do not attempt taps from here.")
    code = sys.stdin.read()
    if not code.strip():
        sys.exit(USAGE)
    from . import helpers
    g = {k: v for k, v in vars(helpers).items() if not k.startswith("_")}
    g["__name__"] = "__main__"
    exec(code, g)


if __name__ == "__main__":
    main()
