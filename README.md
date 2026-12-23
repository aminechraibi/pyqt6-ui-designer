# PyQt6 UI Designer · Modern Python desktop interfaces

[![CI](https://github.com/aminechraibi/pyqt6-ui-designer/actions/workflows/ci.yml/badge.svg)](https://github.com/aminechraibi/pyqt6-ui-designer/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776ab)](https://www.python.org/)
[![PyQt6 Widgets](https://img.shields.io/badge/PyQt6-Widgets-176f49)](https://www.riverbankcomputing.com/software/pyqt/)

An AI coding skill for building a Python GUI or improving an existing PyQt6 application. It pairs a desktop UI/UX workflow with runnable Qt Widgets, Qt Style Sheets (QSS) and interaction tests. Use it for editors, utilities, settings dialogs, data browsers and dashboards.

| Light theme | Dark mode |
| --- | --- |
| [![Light PyQt6 business overview with revenue chart, sales channels and recent orders](docs/screenshots/light.png)](docs/screenshots/light.png) | [![Dark PyQt6 dashboard with navy sidebar, sparklines and monthly goal](docs/screenshots/dark.png)](docs/screenshots/dark.png) |

Windows Qt Widgets captures of the included Folio Studio showcase. Select an image for the full view. The dashboard uses illustrative data.

| Standalone export utility | Controls in dark mode |
| --- | --- |
| [![Export preferences with a slider, radio group and switch](docs/screenshots/utility.png)](docs/screenshots/utility.png) | [![PyQt6 dark controls and semantic badges](docs/screenshots/controls-dark.png)](docs/screenshots/controls-dark.png) |

Explore [project search and status badges](docs/screenshots/projects.png), [the activity tree](docs/screenshots/activity.png) and [inline form validation](docs/screenshots/validation.png).

## Install the skill

### Manual installation

#### Claude Code · All projects

**Replace `YOUR_USERNAME` with your local account name on Windows, Linux or macOS.** Leave `aminechraibi` in the GitHub URL unchanged. If your home directory is in a different location, use its full path. Run only the command for your operating system.

**Windows (PowerShell)**

```powershell
git clone https://github.com/aminechraibi/pyqt6-ui-designer.git "C:\Users\YOUR_USERNAME\.claude\skills\pyqt6-ui-designer"
```

**Linux**

```sh
git clone https://github.com/aminechraibi/pyqt6-ui-designer.git "/home/YOUR_USERNAME/.claude/skills/pyqt6-ui-designer"
```

**macOS**

```sh
git clone https://github.com/aminechraibi/pyqt6-ui-designer.git "/Users/YOUR_USERNAME/.claude/skills/pyqt6-ui-designer"
```

#### Single project

For Claude Code, run this command from your project's root directory.

```sh
git clone https://github.com/aminechraibi/pyqt6-ui-designer.git .claude/skills/pyqt6-ui-designer
```

For Codex use `.agents/skills/pyqt6-ui-designer` as the destination. Keep the entire directory together and reload your assistant.

### AI installation

Copy this prompt into an AI coding assistant with terminal access on your computer. It resolves your home directory automatically.

```text
Install the pyqt6-ui-designer skill for my current user across all projects.
Use https://github.com/aminechraibi/pyqt6-ui-designer.git as the source.

1. Detect my operating system and resolve my actual home directory.
2. For Claude Code, use .claude/skills/pyqt6-ui-designer under my home
   directory. For Codex, use .agents/skills/pyqt6-ui-designer under it.
   If you cannot identify which assistant I use, ask me which one to target.
3. Resolve the full destination path and create the parent folders if needed.
   If the destination already exists, inspect it and report what you found.
   Do not overwrite files or discard local changes.
4. For a new installation, clone the entire repository into that destination.
5. Verify that SKILL.md, references, assets and examples are present.
   Report the full installation path, the version from VERSION and how
   to reload the assistant and try the skill.
```

The [workflow](SKILL.md) works without Python dependencies. Running the examples requires PyQt6.

## Try a design task

- “Use pyqt6-ui-designer to build a distraction-free Markdown editor with a collapsible outline and system theme support.”
- “Refresh this existing settings dialog. Preserve its signals and saved preferences, fix clipping at 150% scaling and test keyboard navigation.”
- “Add filtering to my model/view table and keep sorting consistent across pages.”

## Explore the components

- [Layout and typography](references/design_tokens.md) covers adaptive navigation, long labels, RTL and high-DPI displays.
- [Qt Stylesheets](references/qss_patterns.md) shares palette roles across themes, SVG icons and interaction states.
- [Component library](references/component_library.md) includes validated forms, a command palette, tree and table views, a dock inspector, bar charts and feedback patterns.

From the cloned directory, create and activate a virtual environment with Python 3.10+ on Windows, Linux or macOS. The examples target PyQt6 6.6 or later within Qt 6.

```sh
python -m pip install -r requirements.txt
python -m examples.showcase
```

Run `python -m examples.export` for a standalone utility without dashboard navigation. Test export simulates progress and writes no files.

Try Ctrl+K for commands, Ctrl+B for navigation and the standard Find shortcut for search. On macOS use Command in place of Ctrl. Use the three-dot menu to switch to compact spacing. Settings are held in memory for the preview.

## Test and review

```sh
python -m pip install -r requirements-dev.txt
python scripts/validate.py
ruff check .
python -m pytest -q
python -m examples.capture --output artifacts/baseline
python -m examples.capture --output artifacts/current --compare artifacts/baseline
```

Review the first capture before accepting it. Repeat the last command after changes in the same rendering environment. Pixel comparisons include the compact layout, activity and settings. See the [visual review checklist](references/validation.md) for scaling and accessibility checks.

## Releases

[VERSION](VERSION) drives release tags. Update it with the [changelog](CHANGELOG.md) using SemVer. A push to main that changes the version runs the [CI matrix](.github/workflows/ci.yml) before creating a GitHub release. See [keyword research](docs/discovery.md) for repository naming and discovery sources.

## Support

Found this useful? A coffee goes a long way ☕

<a href='https://ko-fi.com/P5P21ZQGK2' target='_blank'><img height='72' style='border:0px;height:72px;' src='https://storage.ko-fi.com/cdn/kofi6.png?v=6' border='0' alt='Buy Me a Coffee at ko-fi.com' /></a>
