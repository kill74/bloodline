import os
from PIL import Image, ImageDraw, ImageFont

COLS, ROWS = 88, 30
SIZE = 15
FONT_REG = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf"
f_reg = ImageFont.truetype(FONT_REG, SIZE)
f_bold = ImageFont.truetype(FONT_BOLD, SIZE)
CW = (
    int(
        max(
            f_reg.getlength("M"),
            f_reg.getlength("█"),
            f_reg.getlength("●"),
            f_bold.getlength("M"),
            f_bold.getlength("█"),
        )
    )
    + 1
)
CH = SIZE + 6
PAD_TOP = (CH - SIZE) // 2
BG = (13, 17, 23)
FG = (230, 237, 243)
BASE16 = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
COLORS = {
    "black": (40, 40, 50),
    "red": (255, 90, 90),
    "green": (90, 220, 140),
    "yellow": (240, 200, 90),
    "blue": (100, 170, 255),
    "magenta": (220, 130, 255),
    "cyan": (90, 220, 230),
    "white": (240, 240, 245),
    "brightblack": (120, 125, 135),
    "brightred": (255, 130, 130),
    "brightgreen": (140, 245, 180),
    "brightyellow": (255, 225, 140),
    "brightblue": (150, 200, 255),
    "brightmagenta": (240, 180, 255),
    "brightcyan": (150, 245, 250),
    "brightwhite": (255, 255, 255),
}
# Half-block fills for the area chart.
HALF_UP = (223, 226, 231)  # ▀
HALF_DN = (226, 226, 231)  # ▄
BLOCK = (219, 226, 231)  # █
LIGHT = (96, 125, 139)  # ▒
DIMBAR = (38, 50, 56)  # ▒ dim
LOWER_BLOCKS = {"▁": 1, "▂": 2, "▃": 3, "▄": 4, "▅": 5, "▆": 6, "▇": 7}


def ansi256(n):
    if n < 8:
        return COLORS[BASE16[n]]
    if n < 16:
        return COLORS[BASE16[n - 8 + 8]]
    if n < 232:
        v = n - 16
        conv = lambda x: 0 if x == 0 else 55 + x * 40
        return (conv(v // 36), conv((v % 36) // 6), conv(v % 6))
    v = (n - 232) * 10 + 8
    return (v, v, v)


def parse_sgr(codes, bold, reverse, fg, bg):
    parts = [p for p in codes.split(";")] if codes else []
    if not parts:
        parts = ["0"]
    j = 0
    while j < len(parts):
        p = parts[j]
        if p in ("", "0"):
            bold, reverse, fg, bg = False, False, FG, BG
        elif p == "1":
            bold = True
        elif p == "2":
            fg = (150, 155, 165)
        elif p == "22":
            bold = False
        elif p == "39":
            fg = FG
        elif p == "49":
            bg = BG
        elif p == "7":
            reverse = True
        elif p == "27":
            reverse = False
        elif p == "38" and j + 2 < len(parts) and parts[j + 1] == "5":
            fg = ansi256(int(parts[j + 2]))
            j += 2
        elif p == "38" and j + 4 < len(parts) and parts[j + 1] == "2":
            fg = (int(parts[j + 2]), int(parts[j + 3]), int(parts[j + 4]))
            j += 4
        elif p == "48" and j + 2 < len(parts) and parts[j + 1] == "5":
            bg = ansi256(int(parts[j + 2]))
            j += 2
        elif p == "48" and j + 4 < len(parts) and parts[j + 1] == "2":
            bg = (int(parts[j + 2]), int(parts[j + 3]), int(parts[j + 4]))
            j += 4
        elif p.isdigit() and 30 <= int(p) <= 37:
            fg = COLORS[BASE16[int(p) - 30]]
        elif p.isdigit() and 40 <= int(p) <= 47:
            bg = COLORS[BASE16[int(p) - 40]]
        elif p.isdigit() and 90 <= int(p) <= 97:
            fg = COLORS[BASE16[int(p) - 90]]
        elif p.isdigit() and 100 <= int(p) <= 107:
            bg = COLORS[BASE16[int(p) - 100]]
        j += 1
    return bold, reverse, fg, bg


import re

SGR_RE = re.compile(r"\x1b\[([0-9;]*)m")


def render(ansi_text):
    img = Image.new("RGB", (COLS * CW, ROWS * CH), BG)
    d = ImageDraw.Draw(img)
    bold = reverse = False
    fg = FG
    bg = BG
    lines = ansi_text.split("\n")
    for row in range(ROWS):
        line = lines[row] if row < len(lines) else ""
        cy = row * CH
        x = 0
        i = 0
        while i < len(line):
            m = SGR_RE.search(line, i)
            if m is None:
                chunk = line[i:]
                i = len(line)
            else:
                chunk = line[i : m.start()]
            # Draw the chunk under the state accumulated so far, THEN apply
            # the SGR sequence that follows it (applying it first shifts every
            # span's color by one).
            for ch in chunk:
                if x < COLS and ch != " ":
                    cx = x * CW
                    fill = bg if not reverse else fg
                    if fill != BG:
                        d.rectangle([cx, cy, cx + CW - 1, cy + CH - 1], fill=fill)
                    glyph = fg if not reverse else bg
                    if ch == "█":
                        # Solid block glyph: fill the whole cell (seamless bars
                        # and chart surface, like a real terminal).
                        d.rectangle([cx, cy, cx + CW - 1, cy + CH - 1], fill=glyph)
                    elif ch in LOWER_BLOCKS:
                        # Partial lower block: fill the exact bottom fraction so
                        # stacked bars stay seamless and reversed cells cut
                        # cleanly from the top.
                        top = cy + CH - round(CH * LOWER_BLOCKS[ch] / 8)
                        d.rectangle(
                            [cx, top, cx + CW - 1, cy + CH - 1], fill=glyph
                        )
                    elif ch == "▒":
                        # Dithered fill.
                        d.rectangle(
                            [cx + 1, cy + 1, cx + CW - 1, cy + CH - 2], fill=glyph
                        )
                        for yy in range(cy + 2, cy + CH - 2, 2):
                            for xx in range(cx + 2, cx + CW - 2, 2):
                                d.point((xx, yy), fill=BG)
                    else:
                        font = f_bold if bold else f_reg
                        d.text((cx, cy + PAD_TOP), ch, font=font, fill=glyph)
                x += 1
            if m is not None:
                bold, reverse, fg, bg = parse_sgr(m.group(1), bold, reverse, fg, bg)
                i = m.end()
    return img


def is_blank(img):
    extrema = img.getextrema()
    return all(lo == hi == c for (lo, hi), c in zip(extrema, BG))


files = sorted(f for f in os.listdir("/tmp/opencode/frames") if f.endswith(".ansi"))
frames = []
for fn in files:
    text = open(f"/tmp/opencode/frames/{fn}", encoding="utf-8", errors="replace").read()
    frames.append(render(text))

while frames and is_blank(frames[0]):
    frames.pop(0)

out = "/home/guilhermesales/bloodline/docs/assets/demo.gif"
frames[0].save(
    out, save_all=True, append_images=frames[1:], duration=250, loop=0, optimize=True
)
print(f"frames={len(frames)} size={frames[0].size} -> {out}")
