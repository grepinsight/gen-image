"""--model draws one image with a chosen model without touching the config."""

from types import SimpleNamespace

from typer.testing import CliRunner

from gen_image import cli

USED = []
LOGGED = []


class FakeGenerator:
    def __init__(self, model):
        USED.append(model)

    def generate(self, prompt, style, quality, size, output_path, show_prompt, dry_run):
        output_path.write_bytes(b"png")
        return {
            "output_path": output_path,
            "size": size,
            "quality": quality,
            "cost": 0.0,
            "prompt": prompt,
        }


def run(monkeypatch, tmp_path, *flags):
    USED.clear()
    LOGGED.clear()
    config = SimpleNamespace(
        api=SimpleNamespace(provider="gemini", model="gemini-3-pro-image-preview"),
        costs=SimpleNamespace(budget_limit=None, warn_at_percent=80),
        output=SimpleNamespace(auto_copy_wikilink=False),
    )
    monkeypatch.setattr(cli.ConfigManager, "load", lambda self: config)
    monkeypatch.setattr(cli.CostTracker, "__init__", lambda self: None)
    monkeypatch.setattr(
        cli.CostTracker, "log_generation", lambda self, **kw: LOGGED.append(kw), raising=False
    )
    monkeypatch.setattr(cli, "GeminiGenerator", FakeGenerator)
    monkeypatch.setattr(cli, "ImageGenerator", FakeGenerator)
    return CliRunner().invoke(
        cli.app, ["a lighthouse", "-o", str(tmp_path / "a.png"), "--no-copy", *flags]
    )


def test_the_flag_overrides_the_configured_model(monkeypatch, tmp_path):
    result = run(monkeypatch, tmp_path, "--model", "gemini-3.1-flash-image-preview")
    assert result.exit_code == 0, result.output
    assert USED == ["gemini-3.1-flash-image-preview"]


def test_without_the_flag_the_config_model_is_used(monkeypatch, tmp_path):
    result = run(monkeypatch, tmp_path)
    assert result.exit_code == 0, result.output
    assert USED == ["gemini-3-pro-image-preview"]


def test_an_unknown_model_fails_and_names_the_valid_ones(monkeypatch, tmp_path):
    result = run(monkeypatch, tmp_path, "--model", "nope")
    assert result.exit_code == 2
    assert "gemini-3.1-flash-image-preview" in result.output
    assert USED == []


def test_the_cost_log_records_the_model_that_drew(monkeypatch, tmp_path):
    run(monkeypatch, tmp_path, "--model", "gemini-3.1-flash-image-preview")
    assert LOGGED[-1]["provider"] == "gemini"
    assert LOGGED[-1]["model"] == "gemini-3.1-flash-image-preview"


def test_flash_lite_draws_through_gemini(monkeypatch, tmp_path):
    result = run(monkeypatch, tmp_path, "--model", "gemini-3.1-flash-lite-image")
    assert result.exit_code == 0, result.output
    assert USED == ["gemini-3.1-flash-lite-image"]
    assert LOGGED[-1]["provider"] == "gemini"
