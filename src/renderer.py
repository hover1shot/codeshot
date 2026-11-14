import io
import math
from pathlib import Path

from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound
from rich.cells import cell_len
from rich.console import Console, RenderableType
from rich.padding import Padding
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text

from src.theme import MONOKAI_BACKGROUND, MONOKAI_TERMINAL_THEME, SVG_TEMPLATE

DEFAULT_LEXER = "text"
MAX_CONTENT_WIDTH = 120
MIN_CONSOLE_WIDTH = 36
JETBRAINS_MONO_ASPECT_RATIO = 0.6


def normalize_content(content: str) -> str:
    return content.replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")


def resolve_lexer(content: str, lang: str | None, file_path: Path | None) -> str:
    if lang is not None:
        candidate = lang.strip()
        if not candidate:
            return DEFAULT_LEXER
        try:
            get_lexer_by_name(candidate)
            return candidate
        except ClassNotFound:
            return DEFAULT_LEXER

    if file_path is not None:
        guessed = Syntax.guess_lexer(str(file_path), code=content)
        if guessed and guessed != "default":
            return guessed

    return DEFAULT_LEXER


def _line_width(line: str, is_code: bool) -> int:
    plain = line if is_code else Text.from_ansi(line).plain
    return cell_len(plain.expandtabs(4 if is_code else 8))


def calculate_console_width(
    lines: list[str],
    title: str,
    is_code: bool,
    line_numbers: bool,
    max_content_width: int = MAX_CONTENT_WIDTH,
) -> int:
    max_line = max((_line_width(line, is_code) for line in lines), default=1)
    content_width = min(max(max_line, 1), max_content_width)
    gutter_width = len(str(max(len(lines), 1))) + 3 if line_numbers else 0
    needed = content_width + gutter_width + 2
    title_width = math.ceil(cell_len(title) * 0.75) + 15
    max_width = max_content_width + gutter_width + 2
    return max(min(max(needed, title_width), max_width), MIN_CONSOLE_WIDTH)


def _fit_title(title: str, console_width: int) -> str:
    if not title:
        return ""
    available_px = max(console_width * 12 + 16 - 186, 90)
    max_chars = max(int(available_px // 9), 10)
    if len(title) <= max_chars:
        return title
    return title[: max_chars - 3] + "..."


def _build_ansi_renderable(content: str, line_numbers: bool) -> RenderableType:
    if not line_numbers:
        return Padding(Text.from_ansi(content, overflow="fold"), (0, 1))

    raw_lines = content.split("\n")
    digits = len(str(max(len(raw_lines), 1)))
    grid = Table.grid(padding=0, expand=False)
    grid.add_column(no_wrap=True)
    grid.add_column(overflow="fold")

    for i, line in enumerate(raw_lines, start=1):
        grid.add_row(
            Text(f" {i:>{digits}}  ", style="#75715e"),
            Text.from_ansi(line, overflow="fold"),
        )

    return Padding(grid, (0, 1))


def render_to_svg(
    content: str,
    title: str,
    is_code: bool,
    lang: str | None = None,
    file_path: Path | None = None,
    line_numbers: bool = True,
) -> str:
    normalized = normalize_content(content)
    lines = normalized.split("\n") if normalized else [""]

    width = calculate_console_width(lines, title, is_code, line_numbers)
    display_title = _fit_title(title, width)

    console = Console(
        record=True,
        width=width,
        height=max(len(lines) + 20, 25),
        force_terminal=True,
        color_system="truecolor",
        no_color=False,
        file=io.StringIO(),
        _environ={"TERM": "xterm-256color"},
    )

    if is_code:
        lexer = resolve_lexer(normalized, lang, file_path)
        renderable: RenderableType = Syntax(
            normalized,
            lexer,
            theme="monokai",
            line_numbers=line_numbers,
            word_wrap=True,
            background_color=MONOKAI_BACKGROUND,
            padding=(0, 1),
        )
    else:
        renderable = _build_ansi_renderable(normalized, line_numbers)

    console.print(renderable)
    return console.export_svg(
        title=display_title,
        theme=MONOKAI_TERMINAL_THEME,
        code_format=SVG_TEMPLATE,
        font_aspect_ratio=JETBRAINS_MONO_ASPECT_RATIO,
    )
