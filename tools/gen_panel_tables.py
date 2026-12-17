# -*- coding: utf-8 -*-
"""Generate English and Russian table background panels (ico800 & ico1024) from chs templates.

Reconstructs each cell's vertical gradient per scanline before drawing localized labels,
preserving original grid borders and empty input fields pixel-for-pixel.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICO_DIR = os.path.join(REPO_ROOT, "HMI", "ico")
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"

# Exact grid definitions per resolution (all inclusive-exclusive cell interior bounds)
GRIDS = {
    "ico800": {
        "panel_2_0": {
            "cols": [(38, 144), (147, 256), (259, 368), (371, 480), (483, 592), (595, 656)],
            "rows": [(64, 91), (95, 123), (127, 153), (157, 185), (190, 216), (220, 248), (252, 279)],
            "extra_rows": [(331, 355)],
            "bubble": (320, 395, 650, 431),
            "font_size": 14,
            "unit_size": 13,
            "bubble_size": 11,
        },
        "panel_10_0": {
            "cols": [(38, 144), (147, 256), (259, 368), (371, 480), (483, 592), (595, 656)],
            "rows": [(64, 91), (95, 123), (127, 153), (157, 185), (190, 216), (220, 248), (252, 279)],
            "extra_rows": [(331, 355)],
            "bubble": (320, 395, 650, 431),
            "font_size": 14,
            "unit_size": 13,
            "bubble_size": 11,
        },
        "panel_11_0": {
            "cols": [(38, 144), (147, 256), (259, 368), (371, 480), (483, 592), (595, 656)],
            "rows": [(64, 91), (95, 123), (127, 153), (157, 185), (190, 216), (220, 248), (252, 279)],
            "extra_rows": [(305, 328), (331, 355)],
            "bubble": (320, 395, 650, 431),
            "font_size": 14,
            "unit_size": 13,
            "bubble_size": 11,
        },
        "panel_12_0": {
            "cols": [(292, 397), (400, 509), (512, 621), (624, 686)],
            "rows": [(12, 40), (43, 71), (75, 101), (105, 133), (137, 164), (168, 195)],
            "extra_rows": [],
            "bubble": None,
            "font_size": 14,
            "unit_size": 13,
        },
        "panel_51_0": {
            "cols": [(18, 123), (126, 235), (238, 347), (350, 459), (462, 571), (574, 681)],
            "rows": [(204, 231), (235, 263), (267, 293), (297, 325)],
            "extra_rows": [(331, 359), (363, 390), (395, 421), (425, 453)],
            "bubble": None,
            "font_size": 14,
            "unit_size": 13,
        },
    },
    "ico1024": {
        "panel_2_0": {
            "cols": [(64, 237), (241, 418), (422, 599), (603, 781), (785, 962), (966, 1066)],
            "rows": [(86, 120), (124, 161), (166, 200), (205, 241), (245, 280), (285, 321), (325, 361)],
            "extra_rows": [(427, 456)],
            "bubble": (730, 518, 1070, 554),
            "font_size": 18,
            "unit_size": 16,
            "bubble_size": 13,
        },
        "panel_10_0": {
            "cols": [(64, 237), (241, 418), (422, 599), (603, 781), (785, 962), (966, 1066)],
            "rows": [(86, 120), (124, 161), (166, 200), (205, 241), (245, 280), (285, 321), (325, 361)],
            "extra_rows": [(427, 456)],
            "bubble": (730, 518, 1070, 554),
            "font_size": 18,
            "unit_size": 16,
            "bubble_size": 13,
        },
        "panel_11_0": {
            "cols": [(64, 237), (241, 418), (422, 599), (603, 781), (785, 962), (966, 1066)],
            "rows": [(86, 120), (124, 161), (166, 200), (205, 241), (245, 280), (285, 321), (325, 361)],
            "extra_rows": [(393, 422), (427, 456)],
            "bubble": (730, 518, 1070, 554),
            "font_size": 18,
            "unit_size": 16,
            "bubble_size": 13,
        },
        "panel_12_0": {
            "cols": [(465, 639), (645, 823), (829, 1010), (1015, 1116)],
            "rows": [(20, 53), (57, 94), (99, 133), (138, 174), (178, 213), (217, 252)],
            "extra_rows": [],
            "bubble": None,
            "font_size": 18,
            "unit_size": 16,
        },
        "panel_51_0": {
            "cols": [(39, 209), (214, 387), (392, 565), (570, 744), (748, 923), (928, 1100)],
            "rows": [(266, 300), (304, 340), (345, 380), (384, 419)],
            "extra_rows": [(430, 464), (468, 504), (509, 544), (548, 583)],
            "bubble": None,
            "font_size": 18,
            "unit_size": 16,
        },
    },
}

LABELS = {
    "panel_2_0": {
        "eng": {
            "headers": ["Rough", "Semi-Fin", "Fine", "Finish"],
            "row_labels": ["Mode", "Cycles", "Feed Depth", "Grind Speed", "Dress Set", "Wheel Line Spd"],
            "units": ["", "times", "mm", "mm/min", "times", "m/s"],
            "extra": [("Wheel RPM", "RPM")],
            "bubble": [
                [("Dress Set: ", "black"), ("dress when ", "black"), ("Cycles", "red"), (" reaches N.", "black")],
                [("Uses ", "black"), ("Fine", "red"), (" params from ", "black"), ("Dressing", "red"), (" screen.", "black")],
            ],
        },
        "rus": {
            "headers": ["Черновая", "Получист.", "Чистовая", "Финишная"],
            "row_labels": ["Режим", "Циклы", "Глубина под.", "Скор. шлиф.", "Прав. ч/з", "Лин. скор."],
            "units": ["", "раз", "mm", "mm/min", "раз", "m/s"],
            "extra": [("Обор. круга", "RPM")],
            "bubble": [
                [("Правка ч/з: ", "black"), ("правка по числу ", "black"), ("Циклы", "red"), (".", "black")],
                [("Берутся ", "black"), ("чист.", "red"), (" парам. с экрана ", "black"), ("Правка", "red"), (".", "black")],
            ],
        },
    },
    "panel_10_0": {
        "eng": {
            "headers": ["Rough", "Semi-Fin", "Fine", "Finish"],
            "row_labels": ["Mode", "Turns", "Feed Depth", "Grind Speed", "Dress Teeth", "Wheel Line Spd"],
            "units": ["", "rev", "mm", "mm/min", "teeth", "m/s"],
            "extra": [("Wheel RPM", "RPM")],
            "bubble": [
                [("Dress Teeth: ", "black"), ("dress every N ", "black"), ("Turns/Teeth", "red"), (".", "black")],
                [("Uses ", "black"), ("Fine", "red"), (" params from ", "black"), ("Dressing", "red"), (" screen.", "black")],
            ],
        },
        "rus": {
            "headers": ["Черновая", "Получист.", "Чистовая", "Финишная"],
            "row_labels": ["Режим", "Обороты", "Глубина под.", "Скор. шлиф.", "Прав. зуб.", "Лин. скор."],
            "units": ["", "об.", "mm", "mm/min", "зуб.", "m/s"],
            "extra": [("Обор. круга", "RPM")],
            "bubble": [
                [("Прав. зуб.: ", "black"), ("правка через N ", "black"), ("Обор./Зуб", "red"), (".", "black")],
                [("Берутся ", "black"), ("чист.", "red"), (" парам. с экрана ", "black"), ("Правка", "red"), (".", "black")],
            ],
        },
    },
    "panel_11_0": {
        "eng": {
            "headers": ["Rough", "Semi-Fin", "Fine", "Finish"],
            "row_labels": ["Mode", "Cycles", "Feed Depth", "Grind Speed", "Dress Set", "Wheel Line Spd"],
            "units": ["", "times", "mm", "mm/min", "times", "m/s"],
            "extra": [("Head RPM", "RPM"), ("Wheel RPM", "RPM")],
            "bubble": [
                [("Dress Set: ", "black"), ("dress when ", "black"), ("Cycles", "red"), (" reaches N.", "black")],
                [("Uses ", "black"), ("Fine", "red"), (" params from ", "black"), ("Dressing", "red"), (" screen.", "black")],
            ],
        },
        "rus": {
            "headers": ["Черновая", "Получист.", "Чистовая", "Финишная"],
            "row_labels": ["Режим", "Циклы", "Глубина под.", "Скор. шлиф.", "Прав. ч/з", "Лин. скор."],
            "units": ["", "раз", "mm", "mm/min", "раз", "m/s"],
            "extra": [("Обор. бабки", "RPM"), ("Обор. круга", "RPM")],
            "bubble": [
                [("Правка ч/з: ", "black"), ("правка по числу ", "black"), ("Циклы", "red"), (".", "black")],
                [("Берутся ", "black"), ("чист.", "red"), (" парам. с экрана ", "black"), ("Правка", "red"), (".", "black")],
            ],
        },
    },
    "panel_12_0": {
        "eng": {
            "headers": ["Diameter Dir", "Thickness Dir"],
            "row_labels": ["Dress Datum.X", "Dress Datum.Y", "Dress Datum.Z", "Dress Datum.A", "Dress Datum.B"],
            "units": ["mm", "mm", "mm", "°", "°"],
        },
        "rus": {
            "headers": ["По диаметру", "По толщине"],
            "row_labels": ["База правки.X", "База правки.Y", "База правки.Z", "База правки.A", "База правки.B"],
            "units": ["mm", "mm", "mm", "°", "°"],
        },
    },
    "panel_51_0": {
        "eng": {
            "top_headers": ["Group 1", "Group 2", "Group 3", "Group 4", "Group 5"],
            "bot_headers": ["Group 6", "Group 7", "Group 8", "Group 9", "Group 10"],
            "row_labels": ["Teeth", "Rise/Tooth", "Pitch"],
        },
        "rus": {
            "top_headers": ["Группа 1", "Группа 2", "Группа 3", "Группа 4", "Группа 5"],
            "bot_headers": ["Группа 6", "Группа 7", "Группа 8", "Группа 9", "Группа 10"],
            "row_labels": ["Зубьев", "Подъем/зуб", "Шаг"],
        },
    },
}


def erase_cell(arr, x0, y0, x1, y1, mode="p90"):
    """Erase text inside [x0:x1, y0:y1] on RGB channels using per-scanline background estimate."""
    for y in range(y0, y1):
        row = arr[y, x0:x1, :3]
        if mode == "white":
            bg = np.array([250, 250, 250], dtype=np.uint8)
        else:
            bg = np.percentile(row, 88, axis=0).astype(np.uint8)
        arr[y, x0:x1, :3] = bg


def fit_font(draw, text, max_w, base_size, font_path=FONT_REG, min_size=9):
    sz = base_size
    while sz >= min_size:
        f = ImageFont.truetype(font_path, sz)
        bbox = draw.textbbox((0, 0), text, font=f)
        if (bbox[2] - bbox[0]) <= max_w:
            return f
        sz -= 1
    return ImageFont.truetype(font_path, min_size)


def draw_centered(draw, box, text, base_size, font_path=FONT_REG, fill=(15, 15, 15), pad=6):
    if not text:
        return
    x0, y0, x1, y1 = box
    f = fit_font(draw, text, (x1 - x0) - pad * 2, base_size, font_path)
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    draw.text((cx, cy), text, fill=fill, font=f, anchor="mm")


def draw_bubble(draw, box, lines, base_size):
    x0, y0, x1, y1 = box
    max_w = (x1 - x0) - 10
    sz = base_size
    while sz >= 8:
        f = ImageFont.truetype(FONT_REG, sz)
        fits = True
        for segs in lines:
            full = "".join(t for t, _ in segs)
            bb = draw.textbbox((0, 0), full, font=f)
            if (bb[2] - bb[0]) > max_w:
                fits = False
                break
        if fits:
            break
        sz -= 1
    f = ImageFont.truetype(FONT_REG, sz)
    line_h = int(sz * 1.45)
    total_h = line_h * len(lines)
    cur_y = y0 + max(1, ((y1 - y0) - total_h) // 2)
    for segs in lines:
        cur_x = x0 + 6
        for txt, col_name in segs:
            col = (220, 20, 20) if col_name == "red" else (20, 20, 20)
            draw.text((cur_x, cur_y), txt, fill=col, font=f)
            bb = draw.textbbox((cur_x, cur_y), txt, font=f)
            cur_x = bb[2]
        cur_y += line_h


def build_panel(res, name, lng):
    src = os.path.join(ICO_DIR, res, f"{name}_chs.png")
    dst = os.path.join(ICO_DIR, res, f"{name}_{lng}.png")
    im = Image.open(src).convert("RGBA")
    rgba = np.array(im)
    alpha = rgba[:, :, 3].copy()
    arr = rgba[:, :, :3].copy()
    g = GRIDS[res][name]
    lbl = LABELS[name][lng]
    cols = g["cols"]
    rows = g["rows"]

    if name in ("panel_2_0", "panel_10_0", "panel_11_0"):
        for c in range(1, 5):
            erase_cell(arr, cols[c][0], rows[0][0], cols[c][1], rows[0][1])
        for r in range(1, 7):
            erase_cell(arr, cols[0][0], rows[r][0], cols[0][1], rows[r][1])
            erase_cell(arr, cols[5][0], rows[r][0], cols[5][1], rows[r][1])
        for ry in g["extra_rows"]:
            erase_cell(arr, cols[0][0], ry[0], cols[0][1], ry[1])
            erase_cell(arr, cols[5][0], ry[0], cols[5][1], ry[1])
        if g["bubble"]:
            bx0, by0, bx1, by1 = g["bubble"]
            erase_cell(arr, bx0, by0, bx1, by1, mode="white")

        out = Image.fromarray(arr, mode="RGB")
        draw = ImageDraw.Draw(out)
        for idx, txt in enumerate(lbl["headers"]):
            draw_centered(draw, (cols[idx + 1][0], rows[0][0], cols[idx + 1][1], rows[0][1]), txt, g["font_size"])
        for idx, txt in enumerate(lbl["row_labels"]):
            draw_centered(draw, (cols[0][0], rows[idx + 1][0], cols[0][1], rows[idx + 1][1]), txt, g["font_size"])
        for idx, txt in enumerate(lbl["units"]):
            draw_centered(draw, (cols[5][0], rows[idx + 1][0], cols[5][1], rows[idx + 1][1]), txt, g["unit_size"])
        for idx, (rtxt, utxt) in enumerate(lbl["extra"]):
            ry = g["extra_rows"][idx]
            draw_centered(draw, (cols[0][0], ry[0], cols[0][1], ry[1]), rtxt, g["font_size"])
            draw_centered(draw, (cols[5][0], ry[0], cols[5][1], ry[1]), utxt, g["unit_size"])
        if g["bubble"]:
            draw_bubble(draw, g["bubble"], lbl["bubble"], g["bubble_size"])

    elif name == "panel_12_0":
        for c in range(1, 3):
            erase_cell(arr, cols[c][0], rows[0][0], cols[c][1], rows[0][1])
        for r in range(1, 6):
            erase_cell(arr, cols[0][0], rows[r][0], cols[0][1], rows[r][1])
            erase_cell(arr, cols[3][0], rows[r][0], cols[3][1], rows[r][1])
        out = Image.fromarray(arr, mode="RGB")
        draw = ImageDraw.Draw(out)
        for idx, txt in enumerate(lbl["headers"]):
            draw_centered(draw, (cols[idx + 1][0], rows[0][0], cols[idx + 1][1], rows[0][1]), txt, g["font_size"])
        for idx, txt in enumerate(lbl["row_labels"]):
            draw_centered(draw, (cols[0][0], rows[idx + 1][0], cols[0][1], rows[idx + 1][1]), txt, g["font_size"])
        for idx, txt in enumerate(lbl["units"]):
            draw_centered(draw, (cols[3][0], rows[r][0] if False else rows[idx + 1][0], cols[3][1], rows[idx + 1][1]), txt, g["unit_size"])

    elif name == "panel_51_0":
        for c in range(1, 6):
            erase_cell(arr, cols[c][0], rows[0][0], cols[c][1], rows[0][1])
            erase_cell(arr, cols[c][0], g["extra_rows"][0][0], cols[c][1], g["extra_rows"][0][1])
        for r in range(1, 4):
            erase_cell(arr, cols[0][0], rows[r][0], cols[0][1], rows[r][1])
            erase_cell(arr, cols[0][0], g["extra_rows"][r][0], cols[0][1], g["extra_rows"][r][1])
        out = Image.fromarray(arr, mode="RGB")
        draw = ImageDraw.Draw(out)
        for idx, txt in enumerate(lbl["top_headers"]):
            draw_centered(draw, (cols[idx + 1][0], rows[0][0], cols[idx + 1][1], rows[0][1]), txt, g["font_size"])
        for idx, txt in enumerate(lbl["bot_headers"]):
            draw_centered(draw, (cols[idx + 1][0], g["extra_rows"][0][0], cols[idx + 1][1], g["extra_rows"][0][1]), txt, g["font_size"])
        for idx, txt in enumerate(lbl["row_labels"]):
            draw_centered(draw, (cols[0][0], rows[idx + 1][0], cols[0][1], rows[idx + 1][1]), txt, g["font_size"])
            draw_centered(draw, (cols[0][0], g["extra_rows"][idx + 1][0], cols[0][1], g["extra_rows"][idx + 1][1]), txt, g["font_size"])

    out_rgba = np.dstack([np.array(out), alpha])
    Image.fromarray(out_rgba, mode="RGBA").save(dst, optimize=True)
    return dst


def main():
    generated = []
    for res in ("ico800", "ico1024"):
        for name in ("panel_2_0", "panel_10_0", "panel_11_0", "panel_12_0", "panel_51_0"):
            for lng in ("eng", "rus"):
                generated.append(build_panel(res, name, lng))
    print(f"Generated {len(generated)} panel images.")


if __name__ == "__main__":
    main()
