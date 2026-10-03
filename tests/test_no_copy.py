"""--no-copy keeps a scripted run off the clipboard even when the config turns copying on."""

from types import SimpleNamespace

from typer.testing import CliRunner

from gen_image import cli


class FakeGenerator:
    def __init__(self, model):
        pass

    def generate(self, prompt, style, quality, size, output_path, show_prompt, dry_run):
        output_path.write_bytes(b"png")
        return {
            "output_path": output_path,
            "size": size,
            "quality": quality,
            "cost": 0.04,
            "prompt": prompt,
        }


def run(monkeypatch, tmp_path, *flags):
    copied = []
    config = SimpleNamespace(
        api=SimpleNamespace(provider="gemini", model="m"),
        costs=SimpleNamespace(budget_limit=None, warn_at_percent=80),
        output=SimpleNamespace(auto_copy_wikilink=True),
    )
    monkeypatch.setattr(cli.ConfigManager, "load", lambda self: config)
    monkeypatch.setattr(cli.CostTracker, "__init__", lambda self: None)
    monkeypatch.setattr(cli.CostTracker, "log_generation", lambda self, **kw: None, raising=False)
    monkeypatch.setattr(cli, "GeminiGenerator", FakeGenerator)
    monkeypatch.setattr(cli, "copy_to_clipboard", lambda text: copied.append(text) or True)
    out = tmp_path / "a.png"
    result = CliRunner().invoke(cli.app, ["a lighthouse", "-o", str(out), *flags])
    return result, copied


def test_copies_by_default_when_config_says_so(monkeypatch, tmp_path):
    result, copied = run(monkeypatch, tmp_path)
    assert result.exit_code == 0, result.output
    assert copied == ["![[a.png]]"]


def test_no_copy_leaves_the_clipboard_alone(monkeypatch, tmp_path):
    result, copied = run(monkeypatch, tmp_path, "--no-copy")
    assert result.exit_code == 0, result.output
    assert copied == []
