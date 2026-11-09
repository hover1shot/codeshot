from rich.terminal_theme import TerminalTheme

MONOKAI_BACKGROUND = "#272822"
MONOKAI_FOREGROUND = "#f8f8f2"

MONOKAI_TERMINAL_THEME = TerminalTheme(
    background=(39, 40, 34),
    foreground=(248, 248, 242),
    normal=[
        (54, 55, 47),
        (249, 38, 114),
        (166, 226, 46),
        (230, 219, 116),
        (98, 176, 232),
        (174, 129, 255),
        (102, 217, 239),
        (248, 248, 242),
    ],
    bright=[
        (117, 113, 94),
        (255, 85, 145),
        (182, 235, 75),
        (253, 151, 31),
        (130, 200, 255),
        (196, 160, 255),
        (135, 230, 248),
        (255, 255, 248),
    ],
)

SVG_TEMPLATE = """\
<svg class="rich-terminal" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">
    <style>
    .{unique_id}-matrix {{
        font-family: "JetBrains Mono", monospace;
        font-size: {char_height}px;
        line-height: {line_height}px;
        font-variant-east-asian: full-width;
    }}

    .{unique_id}-title {{
        font-size: 15px;
        font-weight: bold;
        font-family: "JetBrains Mono", monospace;
        opacity: 0.85;
    }}

    {styles}
    </style>

    <defs>
    <clipPath id="{unique_id}-clip-terminal">
      <rect x="0" y="0" width="{terminal_width}" height="{terminal_height}" />
    </clipPath>
    {lines}
    </defs>

    {chrome}
    <g transform="translate({terminal_x}, {terminal_y})" clip-path="url(#{unique_id}-clip-terminal)">
    {backgrounds}
    <g class="{unique_id}-matrix">
    {matrix}
    </g>
    </g>
</svg>
"""
