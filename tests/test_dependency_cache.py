"""Offline workflow contract for the pip download cache, no downloads or private inputs."""

import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def identity(root):
    digest = hashlib.sha256()
    for path in sorted((root / "requirements").glob("*.txt")):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


class DependencyCacheTests(unittest.TestCase):
    def test_every_installing_job_keys_the_real_locks(self):
        for name in ("tests.yml", "tests-next.yml", "release.yml"):
            text = (ROOT / ".github/workflows" / name).read_text()
            with self.subTest(workflow=name):
                self.assertIn(
                    "cache: pip\n          cache-dependency-path: requirements/*.txt",
                    text,
                )
                self.assertNotIn("hashFiles('pyproject.toml')", text)
                self.assertNotIn("actions/cache@", text)
                self.assertIn("--require-hashes -r requirements/build.txt", text)
                self.assertIn(
                    "--require-hashes --extra-index-url https://download.pytorch.org/whl/cpu -r requirements/dev.txt",
                    text,
                )
                self.assertIn("--no-deps --no-build-isolation -e ./", text)

    def test_platform_fallback_stays_owned_by_pinned_setup_python(self):
        for name in ("tests.yml", "tests-next.yml", "release.yml"):
            text = (ROOT / ".github/workflows" / name).read_text()
            self.assertIn(
                "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0", text
            )
            self.assertNotIn("restore-keys:", text)
            self.assertNotIn("cache-hit", text)

    def test_version_change_does_not_change_lock_identity(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "requirements").mkdir()
            (root / "requirements/build.txt").write_text(
                "synthetic==1 --hash=sha256:fixture\n"
            )
            (root / "pyproject.toml").write_text('version = "1.0"\n')
            before = identity(root)
            (root / "pyproject.toml").write_text('version = "1.1"\n')
            self.assertEqual(before, identity(root))
            (root / "requirements/build.txt").write_text(
                "synthetic==2 --hash=sha256:changed\n"
            )
            self.assertNotEqual(before, identity(root))

    def test_identity_includes_all_current_locks(self):
        self.assertEqual(
            {p.name for p in (ROOT / "requirements").glob("*.txt")},
            {"build.txt", "core.txt", "dev.txt"},
        )


if __name__ == "__main__":
    unittest.main()
