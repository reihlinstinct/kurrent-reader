"""Regression coverage for the supported Kraken/Python combination."""
from importlib.metadata import version
from pathlib import Path
import re
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def test_supported_python_has_kraken72_or_newer():
    major, minor = map(int, version("kraken").split(".")[:2])
    assert (major, minor) >= (7, 2)
    dependencies = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["dependencies"]
    assert "kraken>=7.2" in dependencies


def test_python314_is_required_not_informational():
    required = (ROOT / ".github/workflows/tests.yml").read_text()
    informational = (ROOT / ".github/workflows/tests-next.yml").read_text()
    assert re.search(r'python-version:.*"3\.14"', required)
    assert not re.search(r'python-version:.*"3\.14"', informational)


def test_neural_segmentation_modules_import():
    # The classic segmentation path has functional synthetic-page tests.
    # Import the neural path without downloading a model or starting training.
    from kraken import blla
    from kraken.lib import vgsl
    assert callable(blla.segment)
    assert callable(vgsl.TorchVGSLModel.load_model)
