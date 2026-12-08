# Changelog

All notable changes to gen-image are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com); this project uses semantic versioning.

## [0.13.0]: 2026-12-09

### Added
- `--json` prints one JSON object for a generation (`output_path`, `format`, `bytes`, `provider`, `model`, `size`, `quality`, `estimated_cost_usd`, `link`, `dry_run`) and a JSON array for `--list-models`. `format` and `bytes` are read from the saved file.
- `--plain/--no-plain`: data only on stdout, no styling. `--plain` forces it at a terminal, `--no-plain` keeps the formatted view through a pipe.

### Changed
- When stdout is piped or `NO_COLOR` is set, a generation prints only the saved path on stdout and `--list-models` prints tab-separated rows. Progress and the summary move to stderr. Output at a terminal is unchanged.

## [0.12.0]: 2026-12-09

### Added
- `gen-image --version` prints the installed version (`gen-image 0.12.0`) and exits, without reading the config or needing an API key.

### Fixed
- `gen_image.__version__` reported `0.1.0`; it now reads the installed version.

## [0.11.1]: 2026-12-09

### Fixed
- Built-in templates (`code-execution-map`, `spectrum-triad`, `metaphor-mapping`, `thought-experiment`, `mnemonic-vocab`, `educational-metaphor`, `visual-comparison`) now ship with an installed copy. They sat in a folder beside the source, so `gen-image --list-templates` printed "No templates found" for anyone who installed the tool instead of running it from a checkout.

## [0.11.0]: 2026-10-11

### Added
- `gemini-3.1-flash-lite-image` as a model: about 5 s a picture against 10 s for flash, at half the cost.

## [0.10.0]: 2026-10-11

### Added
- `--model <id>` (`-m`) picks the image model for one run without editing the config; an unknown id exits 2 and lists the valid ones.

### Fixed
- The cost log records the provider and model that drew each image; it used to log every image as `openai / gpt-image-2`.

## [0.9.0]: 2026-10-03

### Added
- `--no-copy` skips the wikilink clipboard copy, so a server or script calling gen-image never overwrites the clipboard (`auto_copy_wikilink` stays on for interactive use).

## [0.8.0]: 2026-10-01

### Added
- `--output` ending in `.webp` saves WebP (quality 82, via `cwebp`), about 80% smaller than PNG. Keeps the Obsidian vault light for Sync. A missing `cwebp` fails with the install command instead of writing a PNG under a `.webp` name.

## [0.7.0]: 2026-06-30

### Added
- Built-in `code-execution-map` template: turn a source snippet into a labeled
  diagram of where each value lives (host/device, stack/heap, the
  grid->block->thread fabric) and what each line does, via numbered data-flow
  steps between two memory/hardware domains. Tuned for explaining systems and
  GPU code (e.g. CUDA `vecAdd`). Use via
  `gen-image --template code-execution-map --var key=value ...`.

## [0.6.0]: 2026-06-29

### Added
- Three built-in prompt templates aimed at transcript- and podcast-derived
  visuals: `spectrum-triad` (three-point spectrum such as
  fragile/robust/antifragile, one figure per column), `metaphor-mapping`
  (render an abstract concept as its central metaphor with annotated
  metaphor->meaning callouts), and `thought-experiment` (two diverging outcomes
  under a shared setup banner, e.g. ensemble vs time average). Use via
  `gen-image --template <name> --var key=value ...`.

## [0.5.0]: 2026-06-28

### Added
- Two style presets: `manga-strip` (2x4 sequential panel grid for step-by-step
  walkthroughs) and `vintage-blueprint` (patent-style technical drawing for
  inventions, mechanisms, and design rationale). The CLI is now the single source
  of truth for the full preset catalog (`--list-styles`), so agent skills can
  reference styles by name instead of re-defining them.

## [0.4.3]: 2026-06-28

### Added
- README: "Companion: Claude Code / agent skill" section pointing to the
  [gen-image plugin](https://github.com/grepinsight/insight-agent-marketplace/tree/main/plugins/gen-image),
  an agent skill that drives this CLI from Claude Code (natural-language prompts, style selection,
  parallel batch generation, output verification) with install instructions.

## [0.4.2]: 2026-06-28

### Added
- GitHub Actions CI workflow (`.github/workflows/ci.yml`): runs ruff lint + the pytest suite on
  every push and PR to `main`, across Python 3.11/3.12/3.13 via uv.

### Removed
- All references to OpenAI's DALL·E models, which are now deprecated/EOL. Dropped `dall-e-3` from
  the `--list-models` output, the README/docs provider tables, and internal default labels; the
  OpenAI provider now documents only the `gpt-image` family.

## [0.4.1]: 2026-06-28

### Changed
- README: added a "Why gen-image?" section positioning the tool against thin OpenAI image CLIs, Obsidian
  plugins, and mega multi-provider LLM CLIs, with a comparison table and an honest moat-is-taste
  caveat. Makes the value prop (opinionated, cost-aware, scriptable image generation tuned for
  learning material) explicit rather than implied.

## [0.4.0]: 2026-06-28

### Added
- New `first-person` style preset: an immersive, photoreal first-person POV scene (hands at the
  frame bottom, legible on-screen readouts, decision-moment lighting) that drops the viewer inside
  the moment of realization. Use it for "lead with WHY" scenarios and experiential illustrations:
  `gen-image "..." --style first-person`. Previously this had to be hand-written via `--style custom`.

## [0.3.0]: 2026-06-28

### Changed
- Repositioned as a general-purpose CLI: image generation is the headline, and the Obsidian
  wikilink output is now a documented optional convenience rather than the framing.
- `_handle_error` in both generators now returns a helpful `RuntimeError` (raised by the caller
  with the original cause preserved) instead of printing and re-raising the raw exception, so
  every API failure surfaces a clear, non-empty message.

### Added
- MkDocs documentation site and an MIT license.

### Removed
- Stale `tests/test_cli_overrides.py`, which tested a `--model`/`--provider`/`compare`/`--ref`
  flag surface that the current CLI no longer exposes.

## [0.2.0]: 2026-06-23

### Added
- Auto-load API keys from `~/.config/gen-image/.env` on every run (`config.load_config_env`). Non-interactive callers (cron jobs, scripts shelling out to `gen-image`) no longer need a shell `export` to resolve `GEMINI_API_KEY` / `GOOGLE_API_KEY` / `OPENAI_API_KEY`. An exported environment variable still takes precedence over the file. Zero new dependency (tiny stdlib parser; handles `export ` prefix, quotes, comments, blanks).
- `config.config_dir()` helper to resolve the config directory (honors `XDG_CONFIG_HOME`).

### Changed
- `ConfigManager` now resolves its config path via `config_dir()` (single source of truth).
