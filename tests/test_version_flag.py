"""--version prints the installed version and exits before any other work."""

from importlib.metadata import version

from typer.testing import CliRunner

import gen_image
from gen_image import cli


def test_version_flag_prints_the_installed_version():
    result = CliRunner().invoke(cli.app, ["--version"])
    assert result.exit_code == 0
    assert result.output.strip() == f"gen-image {version('gen-image')}"


def test_version_flag_needs_no_config_or_prompt(monkeypatch):
    """A broken config must not stop a version check."""

    def no_config(self):
        raise AssertionError("--version loaded the config")

    monkeypatch.setattr(cli.ConfigManager, "load", no_config)
    assert CliRunner().invoke(cli.app, ["--version"]).exit_code == 0


def test_package_version_matches_the_installed_metadata():
    """`__version__` was a hardcoded 0.1.0 while the project reached 0.11."""
    assert gen_image.__version__ == version("gen-image")
