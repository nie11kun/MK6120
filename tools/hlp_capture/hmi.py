"""SinuTrain 4.93 HF5 HMI driver for MK6120 help-doc captures.

Usage (from MK6120 root):
    python tools/hlp_capture/hmi.py shot welcome
    python tools/hlp_capture/hmi.py hs 1 | vs 3 | key CUSTOM | click 400 300 | lang eng
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "vm_bridge"))
import host_sinutrain_shot as bridge  # noqa: E402
from PIL import Image, ImageChops, ImageStat  # noqa: E402

import inventory  # noqa: E402

RAW = os.path.join(HERE, "raw") if inventory.LANG == "chs" else os.path.join(HERE, "raw", inventory.LANG)
HMI_X0, HMI_Y0 = 150, 72

KEYS = {
    "MACHINE": (1230, 208), "PROGRAM": (1288, 208), "OFFSET": (1344, 208),
    "PROGRAM_MANAGER": (1230, 265), "ALARM": (1288, 265), "CUSTOM": (1344, 265),
    "MENU_SELECT": (1230, 322), "MENU_FUNCTION": (1288, 322), "MENU_USER": (1344, 322),
    "ALARM_CANCEL": (1152, 400), "NEXT_WINDOW": (1230, 400), "UP": (1287, 400), "PAGE_UP": (1344, 400),
    "GROUP_CHANNEL": (1152, 457), "LEFT": (1230, 457), "SELECT": (1287, 457), "RIGHT": (1344, 457),
    "INSERT": (1422, 457),
    "HELP": (1152, 514), "END": (1230, 514), "DOWN": (1287, 514), "PAGE_DOWN": (1344, 514),
    "INPUT": (1422, 514),
}

SHORTCUTS = {
    **{f"HS{i}": f"{{F{i}}}" for i in range(1, 9)},
    **{f"VS{i}": f"+{{F{i}}}" for i in range(1, 9)},
    "RECALL": "{F9}", "ETC": "+{F9}", "MENU_SELECT": "{F10}", "MACHINE": "+{F10}",
    "CHANNEL": "{F11}", "HELP": "{F12}", "PAGE_UP": "{PGUP}", "PAGE_DOWN": "{PGDN}",
    "INPUT": "{ENTER}", "INSERT": "{INSERT}", "ALARM_CANCEL": "{ESC}",
}


def hotkey(name, wait_ms=700):
    keys(SHORTCUTS[name], wait_ms)


def _rect():
    return bridge.send_cmd("status")["data"]["sinutrainRect"]


_R = None


def click_screen(sx, sy, wait_ms=500):
    global _R
    if _R is None:
        _R = _rect()
    rx = (sx - _R["left"]) / _R["width"]
    ry = (sy - _R["top"]) / _R["height"]
    bridge.send_cmd("click_rel", rx=rx, ry=ry, waitMs=wait_ms)


def click(x, y, wait_ms=500):
    click_screen(HMI_X0 + x, HMI_Y0 + y, wait_ms)


def hs(i, wait_ms=900):
    click(50 + 100 * (i - 1), 578, wait_ms)


def vs(i, wait_ms=900):
    click(750, 64 + 66 * (i - 1), wait_ms)


def recall(wait_ms=800):
    click(13, 545, wait_ms)


def key(name, wait_ms=700):
    click_screen(*KEYS[name], wait_ms=wait_ms)


def keys(text, wait_ms=400):
    bridge.send_cmd("send_keys", keys=text, waitMs=wait_ms)


def toggle(y, index=1, x=330):
    """Select an enum item by clicking field (x,y), opening SELECT list, pressing DOWN `index` times, and INPUT."""
    click(x, y, 400)
    key("SELECT", 600)
    for _ in range(index):
        key("DOWN", 300)
    key("INPUT", 700)


def _grab_crop():
    bridge.send_cmd("screenshot", filename="_hlp_full.png")
    im = Image.open(os.path.join(bridge.OUT_DIR, "_hlp_full.png")).convert("RGB")
    return im.crop((HMI_X0, HMI_Y0, HMI_X0 + 800, HMI_Y0 + 600))


def _mean_diff(im1, im2, box=(0, 42, 695, 545)):
    diff = ImageChops.difference(im1.crop(box), im2.crop(box))
    st = ImageStat.Stat(diff)
    return sum(st.mean) / 3.0


def _grid_populated(im):
    body = im.crop((20, 110, 670, 500))
    dark = sum(1 for r, g, b in body.getdata() if r < 95 and g < 95 and b < 95)
    return dark > 250


def shot(name, full=False):
    os.makedirs(RAW, exist_ok=True)
    if full:
        bridge.send_cmd("screenshot", filename="_hlp_full.png")
        im = Image.open(os.path.join(bridge.OUT_DIR, "_hlp_full.png")).convert("RGB")
        out = os.path.join(RAW, f"{name}.png")
        im.crop((HMI_X0, HMI_Y0, HMI_X0 + 800, HMI_Y0 + 600)).save(out)
        im.save(os.path.join(RAW, f"{name}_full.png"))
        return out
    out = os.path.join(RAW, f"{name}.png")
    _grab_crop().save(out)
    return out


def wait_and_shot(name, action_fn=None, slow=False, expect_change=True):
    """Run action_fn (if given), wait for screen transition + load stability, then save 800x600 crop."""
    os.makedirs(RAW, exist_ok=True)
    before = _grab_crop() if (action_fn and expect_change) else None
    if action_fn:
        action_fn()
    timeout = 18.0 if slow else 8.0
    settle_gap = 1.3 if slow else 0.7
    need_stable = 2 if slow else 1
    t0 = time.time()
    switched = not (action_fn and expect_change)
    prev = None
    stable = 0
    cur = _grab_crop()
    while time.time() - t0 < timeout:
        if not switched:
            if _mean_diff(before, cur) > 2.0:
                switched = True
                prev = cur
            else:
                time.sleep(0.4)
                cur = _grab_crop()
                continue
        time.sleep(settle_gap)
        cur = _grab_crop()
        if prev is not None and _mean_diff(prev, cur) < 0.35:
            if not slow or _grid_populated(cur):
                stable += 1
                if stable >= need_stable:
                    break
        else:
            stable = 0
        prev = cur
    out = os.path.join(RAW, f"{name}.png")
    cur.save(out)
    return out


LANG_ROW = {"eng": 158, "chs": 178}


def set_language(lng, settle=10):
    if lng not in LANG_ROW:
        raise ValueError(f"Language '{lng}' is not installed in VM SinuTrain (available: {list(LANG_ROW)})")
    key("MENU_SELECT", 900)
    hs(6, 1500)
    vs(3, 1200)
    click(300, LANG_ROW[lng], 500)
    vs(8, 500)
    time.sleep(settle)


def ensure_welcome():
    """Navigate cleanly back to the Custom Welcome screen."""
    key("CUSTOM", 1000)
    for _ in range(3):
        p = shot("_probe_wel")
        im = Image.open(p).convert("RGB")
        # Inside a_grind/a_process/etc., bottom HS1 (x=25, y=575) has an icon != plain gray.
        r1, g1, b1 = im.getpixel((30, 575))
        os.remove(p)
        if abs(r1 - g1) < 10 and abs(g1 - b1) < 10 and 150 < r1 < 235:
            break
        hs(8, 900)


def _is_welcome_ext():
    p = shot("_probe_ext")
    im = Image.open(p).convert("RGB").crop((705, 45, 745, 95))
    os.remove(p)
    # Extended menu VS1 has green circle icon; Main menu VS1 has blue/white icon & VS2 is non-empty
    green = sum(1 for r, g, b in im.getdata() if g > 140 and g > r + 40 and g > b + 20)
    return green > 40


def welcome_main_menu():
    ensure_welcome()
    if _is_welcome_ext():
        vs(8, 900)


def welcome_ext_menu():
    ensure_welcome()
    if not _is_welcome_ext():
        vs(8, 900)


def import_repo_and_refresh():
    print(bridge.send_cmd("import_mk6120", timeout=180.0)["message"])
    set_language("chs" if inventory.LANG == "eng" else "eng")
    set_language(inventory.LANG)
    welcome_main_menu()


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "shot":
        print(shot(args[0], full="--full" in args))
    elif cmd == "hs":
        hs(int(args[0]))
    elif cmd == "vs":
        vs(int(args[0]))
    elif cmd == "key":
        key(args[0])
    elif cmd == "click":
        click(int(args[0]), int(args[1]))
    elif cmd == "recall":
        recall()
    elif cmd == "import":
        import_repo_and_refresh()
    elif cmd == "lang":
        set_language(args[0])
