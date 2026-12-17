"""Batch screenshot capture for MK6120 SinuTrain 4.93 HF5 (chs / eng).

Uses hmi.wait_and_shot() to verify screen transitions and GRID/table load stability before saving.
Usage: python tools/hlp_capture/capture_mk6120.py --lng chs|eng [--reload]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hmi  # noqa: E402
import inventory  # noqa: E402


def apply_preset(key_fn, btn_idx):
    hmi.welcome_main_menu()
    hmi.vs(1, 1000)
    key_fn(btn_idx, 600)
    hmi.hs(8, 900)


def capture_lang(lng):
    hmi.set_language(lng, settle=8)
    raw_dir = os.path.join(HERE, "raw") if lng == "chs" else os.path.join(HERE, "raw", lng)
    os.makedirs(raw_dir, exist_ok=True)
    hmi.RAW = raw_dir

    # Reset GUD to default flat-broach state (VS1)
    apply_preset(hmi.vs, 1)

    # 1. Welcome, Backup/Restore (with Mode=Backup expanded, then restored), Setting PW
    hmi.welcome_main_menu()
    hmi.wait_and_shot("welcome_main", expect_change=False)

    hmi.wait_and_shot("backup_restore", lambda: (hmi.vs(2, 900), hmi.toggle(92, index=1, x=585)), slow=False)
    hmi.toggle(92, index=0, x=585)
    hmi.hs(8, 900)

    hmi.welcome_ext_menu()
    hmi.wait_and_shot("setting_pw", lambda: hmi.vs(1, 1000))
    hmi.hs(8, 900)
    hmi.welcome_main_menu()

    # 2. Grinding setup & all 11 masks (a_grind.com)
    hmi.wait_and_shot("grind_setup", lambda: hmi.hs(7, 1000))
    for idx, name in [(1, "workpiece"), (2, "grind_rake"), (3, "grind_back"),
                      (4, "grind_relief"), (5, "grind_through"), (6, "grind_backoff"),
                      (7, "grind_toothend")]:
        hmi.wait_and_shot(name, lambda i=idx: hmi.vs(i, 900), slow=(name == "workpiece"))
    hmi.vs(8, 900)
    for idx, name in [(1, "grind_magchuck"), (2, "grind_id")]:
        hmi.wait_and_shot(name, lambda i=idx: hmi.vs(i, 900))
    hmi.vs(8, 900)

    # 3. Dressing screens (VS1=interpolation, VS4=forming roller, VS5=diamond)
    # 3a. Interpolation + Main + History (DRESSER[1]=1 via default VS1 preset)
    hmi.wait_and_shot("dress_main", lambda: hmi.hs(3, 1000))
    hmi.wait_and_shot("dress_roller_interp", lambda: hmi.vs(1, 900))
    hmi.hs(3, 900)
    hmi.wait_and_shot("dress_history", lambda: hmi.vs(5, 900), slow=True)
    hmi.vs(8, 900)

    # 3b. Plunge forming roller (DRESSER[1]=4 via VS4 preset)
    apply_preset(hmi.vs, 4)
    hmi.hs(7, 1000)
    hmi.hs(3, 1000)
    hmi.wait_and_shot("dress_roller_form", lambda: hmi.vs(2, 900))

    # 3c. Diamond dresser (DRESSER[1]=6 via VS5 preset)
    apply_preset(hmi.vs, 5)
    hmi.hs(7, 1000)
    hmi.hs(3, 1000)
    hmi.wait_and_shot("dress_diamond", lambda: hmi.vs(3, 900))

    # 4. Round broach mode (VS2 preset) for grind_helical (VS3 on page 2) & meas_data / meas_flute_data
    apply_preset(hmi.vs, 2)
    hmi.hs(7, 1000)
    hmi.vs(8, 900)
    hmi.wait_and_shot("grind_helical", lambda: hmi.vs(3, 900))
    hmi.vs(8, 900)
    hmi.wait_and_shot("meas_data", lambda: hmi.hs(6, 1000), slow=True)
    hmi.wait_and_shot("meas_flute_data", lambda: hmi.vs(5, 900), slow=True)

    # 5. Back to flat default (VS1 preset) -> Auto Meas, Grind Data, Datum Data/Calib
    apply_preset(hmi.vs, 1)
    hmi.hs(7, 1000)
    hmi.wait_and_shot("auto_meas", lambda: hmi.hs(4, 1000))
    hmi.wait_and_shot("grind_data", lambda: hmi.hs(5, 1000), slow=True)
    hmi.wait_and_shot("datum_data", lambda: hmi.hs(7, 1000), slow=True)
    hmi.wait_and_shot("datum_calib", lambda: hmi.vs(2, 900), slow=True)

    # 6. Process screens via GUD helper (LADAO[38] = 0,1,2,3,4,5,8)
    proc_jobs = [
        (hmi.vs, 7, "proc_rake_root"),
        (hmi.vs, 8, "proc_through"),
        (hmi.hs, 1, "proc_relief"),
        (hmi.hs, 2, "proc_backoff"),
        (hmi.hs, 3, "proc_back_root"),
        (hmi.hs, 4, "proc_common"),
        (hmi.hs, 7, "proc_helical_root"),
    ]
    for fn, idx, name in proc_jobs:
        apply_preset(fn, idx)
        hmi.hs(7, 1000)
        hmi.wait_and_shot(name, lambda: hmi.hs(2, 1000), slow=True)

    # Restore default preset (VS1) and return to Welcome
    apply_preset(hmi.vs, 1)
    hmi.welcome_main_menu()
    print(f"[{lng}] captured screens into {raw_dir}")


if __name__ == "__main__":
    if "--reload" in sys.argv:
        hmi.set_language("eng" if inventory.LANG == "chs" else "chs", settle=8)
    capture_lang(inventory.LANG)
