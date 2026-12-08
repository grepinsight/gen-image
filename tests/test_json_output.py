"""--json and piped output: stdout carries the data, human-facing text goes to stderr."""

import json
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from gen_image import cli, output

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 32


class FakeGenerator:
    """Stands in for a provider: writes bytes, prints progress like the real ones."""

    data = PNG

    def __init__(self, model):
        self.model = model

    def generate(self, prompt, style, quality, size, output_path, show_prompt, dry_run):
        output.console.print("Generation Configuration")
        if output_path:
            output_path.write_bytes(self.data)
        return {
            "output_path": str(output_path) if output_path else None,
            "size": size,
            "quality": quality,
            "cost": 0.04,
            "prompt": f"styled: {prompt}",
        }


class FailingGenerator(FakeGenerator):
    def generate(self, *args, **kwargs):
        raise RuntimeError("quota exceeded")


@pytest.fixture
def run(monkeypatch):
    config = SimpleNamespace(
        api=SimpleNamespace(provider="gemini", model="gemini-3-pro-image-preview"),
        costs=SimpleNamespace(budget_limit=None, warn_at_percent=80),
        output=SimpleNamespace(auto_copy_wikilink=False),
    )
    monkeypatch.setattr(cli.ConfigManager, "load", lambda self: config)
    monkeypatch.setattr(cli.CostTracker, "__init__", lambda self: None)
    monkeypatch.setattr(cli.CostTracker, "log_generation", lambda self, **kw: None, raising=False)
    monkeypatch.setattr(cli, "GeminiGenerator", FakeGenerator)
    monkeypatch.delenv("NO_COLOR", raising=False)
    return lambda *args: CliRunner().invoke(cli.app, [str(a) for a in args])


def test_json_result_is_the_only_thing_on_stdout(run, tmp_path):
    target = tmp_path / "square.png"
    result = run("a blue square", "-o", target, "--json")

    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload == {
        "output_path": str(target.resolve()),
        "format": "png",
        "bytes": len(PNG),
        "provider": "gemini",
        "model": "gemini-3-pro-image-preview",
        "size": "1024x1024",
        "quality": "standard",
        "estimated_cost_usd": 0.04,
        "link": "![[square.png]]",
        "dry_run": False,
    }
    assert "Generation Configuration" in result.stderr


def test_json_reports_the_format_actually_written(run, tmp_path, monkeypatch):
    """Gemini returns JPEG bytes under a .png name; the caller should not need `file`."""
    monkeypatch.setattr(FakeGenerator, "data", JPEG)
    result = run("a blue square", "-o", tmp_path / "square.png", "--json")
    assert json.loads(result.stdout)["format"] == "jpeg"


def test_json_reports_the_renamed_path_when_the_file_existed(run, tmp_path):
    target = tmp_path / "square.png"
    target.write_bytes(PNG)
    payload = json.loads(run("a blue square", "-o", target, "--json").stdout)
    assert payload["output_path"] != str(target.resolve())
    assert payload["bytes"] == len(PNG)


def test_json_dry_run_writes_nothing(run, tmp_path):
    target = tmp_path / "square.png"
    payload = json.loads(run("a blue square", "-o", target, "--json", "--dry-run").stdout)
    assert payload["dry_run"] is True
    assert payload["bytes"] is None and payload["format"] is None
    assert not target.exists()


def test_json_failure_leaves_stdout_empty(run, tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "GeminiGenerator", FailingGenerator)
    result = run("a blue square", "-o", tmp_path / "square.png", "--json")
    assert result.exit_code == 1
    assert result.stdout == ""
    assert "quota exceeded" in result.stderr


def test_list_models_json_marks_exactly_one_active(run):
    result = run("--list-models", "--json")
    assert result.exit_code == 0, result.output
    models = json.loads(result.stdout)
    assert [m["id"] for m in models if m["active"]] == ["gemini-3-pro-image-preview"]
    assert set(models[0]) == {"provider", "id", "description", "active"}
    assert len(models) == sum(len(v) for v in cli.AVAILABLE_MODELS.values())


def test_json_is_refused_for_a_command_that_has_no_json_shape(run):
    result = run("--list-styles", "--json")
    assert result.exit_code == 2
    assert result.stdout == ""
    assert "--json" in result.stderr


def test_piped_generation_prints_only_the_path(run, tmp_path):
    """CliRunner's stdout is not a terminal, so this is the piped default."""
    target = tmp_path / "square.png"
    result = run("a blue square", "-o", target)
    assert result.exit_code == 0, result.output
    assert result.stdout == f"{target.resolve()}\n"
    assert "Image generated successfully" in result.stderr


def test_piped_list_models_is_tab_separated(run):
    rows = [line.split("\t") for line in run("--list-models").stdout.splitlines()]
    assert all(len(row) == 4 for row in rows)
    assert ["gemini", "gemini-3-pro-image-preview", "active"] in [row[:3] for row in rows]


def test_no_plain_keeps_the_human_view_through_a_pipe(run, tmp_path):
    result = run("a blue square", "-o", tmp_path / "square.png", "--no-plain")
    assert "Image generated successfully" in result.stdout
    assert "Wikilink:" in result.stdout


def test_piped_info_commands_still_print_to_stdout(run):
    """`gen-image --list-styles | grep x` must keep working."""
    assert "educational-cartoon" in run("--list-styles").stdout


@pytest.mark.parametrize(
    ("flag", "no_color", "is_tty", "expected"),
    [
        (None, None, True, False),
        (None, None, False, True),
        (None, "1", True, True),
        (True, None, True, True),
        (False, "1", False, False),
    ],
)
def test_use_plain(monkeypatch, flag, no_color, is_tty, expected):
    monkeypatch.setattr(output.sys, "stdout", SimpleNamespace(isatty=lambda: is_tty))
    if no_color is None:
        monkeypatch.delenv("NO_COLOR", raising=False)
    else:
        monkeypatch.setenv("NO_COLOR", no_color)
    assert output.use_plain(flag) is expected
