# codeshot

CLI tool for generating PNG screenshots from source code files or ANSI terminal output. Built with `rich`, `resvg-py`, and `pillow`, packaged into a standalone binary via PyInstaller.

![codeshot example](docs/example.png)

## Install

Requires Python 3.11+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python main.py script.py
ls -la --color=always | python main.py -o term.png
cat config.json | python main.py -l json --title config.json --line-numbers -o config.png
python main.py app.py --bg "#282a36" --padding 64 --no-line-numbers -o out/shot.png
```

## Options

| Option | Default | Description |
|---|---|---|
| `FILE` | `None` | Source file path (takes priority over stdin) |
| `-o, --output` | `codeshot.png` | Output PNG file path |
| `-l, --lang` | auto / ANSI | Syntax lexer name (forces code mode on stdin) |
| `--title` | filename / `Terminal` | Window header title |
| `--bg` | `#1e1e2e` | Background color (`#RGB` or `#RRGGBB`) |
| `--line-numbers / --no-line-numbers` | on for files, off for stdin | Toggle line numbers |
| `--padding` | `48` | Outer padding in logical pixels |

## Build binary

```bash
python build.py
```

Outputs a single executable to `dist/codeshot` (`dist/codeshot.exe` on Windows).

Bundled font: JetBrains Mono (SIL Open Font License 1.1).
