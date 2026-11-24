import sys
from pathlib import Path

import typer

from src.compositor import HEX_COLOR_PATTERN, compose_png
from src.renderer import render_to_svg

app = typer.Typer(
    add_completion=False,
    no_args_is_help=False,
    help="Generate PNG screenshots from source code or terminal output.",
)


def _fail(message: str) -> None:
    typer.secho(f"Error: {message}", fg=typer.colors.RED, err=True)
    raise typer.Exit(code=1)


def _validate_options(bg: str, output: Path, padding: int) -> None:
    if not HEX_COLOR_PATTERN.fullmatch(bg):
        _fail(f"Invalid --bg color '{bg}'. Expected #RGB or #RRGGBB.")

    if output.suffix.lower() != ".png":
        _fail(f"Unsupported output extension '{output.name}'. Only .png is supported.")

    if output.exists() and output.is_dir():
        _fail(f"Output path is a directory: {output}")

    if padding < 0:
        _fail("--padding must be >= 0.")


def _read_source(file: Path | None, ctx: typer.Context) -> str:
    if file is not None:
        if not file.exists():
            _fail(f"File not found: {file}")
        if not file.is_file():
            _fail(f"Not a file: {file}")
        try:
            content = file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            _fail(f"Cannot decode file as UTF-8: {file}")
        except OSError as exc:
            _fail(f"Failed to read {file}: {exc}")
        if not content.strip("\r\n"):
            _fail(f"File is empty: {file}")
        return content

    if sys.stdin.isatty():
        typer.echo(ctx.get_help())
        raise typer.Exit(code=1)

    try:
        content = sys.stdin.read()
    except UnicodeDecodeError:
        _fail("Cannot decode stdin as UTF-8.")
    except OSError as exc:
        _fail(f"Failed to read stdin: {exc}")

    if not content:
        typer.echo(ctx.get_help())
        raise typer.Exit(code=1)
    if not content.strip("\r\n"):
        _fail("Stdin input is empty.")
    return content


@app.command(help="Generate PNG screenshots from source code or terminal output.")
def main(
    ctx: typer.Context,
    file: Path | None = typer.Argument(
        None,
        help="Source file path (takes priority over stdin).",
    ),
    output: Path = typer.Option(
        Path("codeshot.png"),
        "-o",
        "--output",
        help="Output PNG file path.",
    ),
    lang: str | None = typer.Option(
        None,
        "-l",
        "--lang",
        help="Syntax highlighting language (useful with stdin).",
    ),
    title: str | None = typer.Option(
        None,
        "--title",
        help="Window title (defaults to filename or 'Terminal').",
    ),
    bg: str = typer.Option(
        "#1e1e2e",
        "--bg",
        help="Background HEX color (#RGB or #RRGGBB).",
    ),
    line_numbers: bool | None = typer.Option(
        None,
        "--line-numbers/--no-line-numbers",
        help="Show line numbers (default: on for files, off for stdin).",
    ),
    padding: int = typer.Option(
        48,
        "--padding",
        help="Outer background padding in logical pixels (>= 0).",
    ),
) -> None:
    _validate_options(bg, output, padding)
    content = _read_source(file, ctx)

    resolved_title = (
        title if title is not None else (file.name if file is not None else "Terminal")
    )
    resolved_line_numbers = (
        line_numbers if line_numbers is not None else (file is not None)
    )
    is_code = (file is not None) or (lang is not None)

    try:
        svg_content = render_to_svg(
            content,
            title=resolved_title,
            is_code=is_code,
            lang=lang,
            file_path=file,
            line_numbers=resolved_line_numbers,
        )
        image = compose_png(svg_content, bg_hex=bg, padding=padding)
        output.parent.mkdir(parents=True, exist_ok=True)
        image.save(output, format="PNG")
    except FileNotFoundError as exc:
        _fail(str(exc))
    except OSError as exc:
        _fail(f"Failed to save image {output}: {exc}")

    typer.echo(f"Saved: {output}")
