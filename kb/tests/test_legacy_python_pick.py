"""The legacy shell entry points (session_handoff.sh, vault_git.sh) pick their Python like the plugin hooks
(DEC-2026-12-08-03): STRATA_PYTHON when set, else the kit's .venv/bin/python, else python3. A fresh machine's python3
has no PyYAML, so falling straight back to it stopped every kit command the scripts call."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]

# Logs who was called with what, then behaves: kb commands fail (both scripts tolerate that), python -c runs for real.
FAKE = """#!{py}
import os, sys
a = sys.argv[1:]
with open(os.environ["PICK_LOG"], "a", encoding="utf-8") as f:
    f.write({name!r} + " " + " ".join(a[:3]) + "\\n")
if a and a[0].endswith("/kb"):
    sys.exit(0 if a[1:2] == ["machine"] else 1)
os.execv({py!r}, [{py!r}] + a)
"""


def git(cwd: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True, check=True).stdout


class LegacyPythonPickTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.kit = self.root / "kit"
        (self.kit / "kb" / "legacy").mkdir(parents=True)
        for name in ("session_handoff.sh", "vault_git.sh"):
            shutil.copy2(KIT / "kb" / "legacy" / name, self.kit / "kb" / "legacy" / name)
        self.log = self.root / "calls.log"
        self.venv_py = self.fake(self.kit / ".venv" / "bin" / "python", "venv")
        self.env = {k: v for k, v in os.environ.items() if k != "STRATA_PYTHON"}
        self.env.update(PICK_LOG=str(self.log), STRATA_ENV="this-mac")

    def tearDown(self):
        self.tmp.cleanup()

    def fake(self, path: Path, name: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(FAKE.format(py=sys.executable, name=name), encoding="utf-8")
        path.chmod(0o755)
        return path

    def calls(self) -> list[str]:
        return self.log.read_text(encoding="utf-8").splitlines() if self.log.is_file() else []

    def handoff(self) -> None:
        vault, project = self.root / "vault", self.root / "demo"
        vault.mkdir(); project.mkdir()
        subprocess.run(["bash", str(self.kit / "kb" / "legacy" / "session_handoff.sh"), "pick-test"], cwd=project,
                       env={**self.env, "STRATA_VAULT": str(vault)}, capture_output=True, text=True, timeout=60)

    def test_handoff_uses_kit_venv_without_strata_python(self):
        self.handoff()
        kb_calls = [c for c in self.calls() if "/kb " in c]
        self.assertTrue(kb_calls, self.calls())
        self.assertTrue(all(c.startswith("venv ") for c in self.calls()), self.calls())

    def test_handoff_prefers_strata_python(self):
        other = self.fake(self.root / "other" / "python", "strata_python")
        self.env["STRATA_PYTHON"] = str(other)
        self.handoff()
        self.assertTrue(self.calls())
        self.assertTrue(all(c.startswith("strata_python ") for c in self.calls()), self.calls())

    def test_vault_git_machine_check_uses_kit_venv(self):
        origin, vault = self.root / "origin.git", self.root / "vault"
        subprocess.run(["git", "init", "--quiet", "--bare", "-b", "main", str(origin)], check=True)
        subprocess.run(["git", "clone", "--quiet", str(origin), str(vault)], check=True, capture_output=True)
        git(vault, "config", "user.email", "t@t"); git(vault, "config", "user.name", "t")
        session = vault / "projects/p/sessions/s.md"
        session.parent.mkdir(parents=True)
        session.write_text("---\ntype: session\nmachine: this-mac\n---\nx\n")
        subprocess.run(["sh", str(self.kit / "kb" / "legacy" / "vault_git.sh"), "commit-push", "msg", "projects/p"],
                       env={**self.env, "STRATA_VAULT": str(vault)}, capture_output=True, text=True, timeout=60)
        self.assertIn("venv " + str(self.kit / "kb") + " machine check-session", self.calls())


if __name__ == "__main__":
    unittest.main()
