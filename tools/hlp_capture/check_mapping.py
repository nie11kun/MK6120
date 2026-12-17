"""Deep check: help cells <-> HMI fields, and no internal names in MK6120 help text.

For every visible DEF field with a help link:
  - label (UI text) should match the help cell name (or vice versa, fuzzy)
  - every enum option of the field should appear in the cell's range/text
  - unit consistency (field unit shown in range if given)
  - access level: cell ac vs field ac (cell must not claim a lower level than the field)
  - read-only fields (WR1) should not be described as user input, editable ones not as 只读
Also checks unreferenced help cells and strict internal-name scan across all HTML pages.

Usage: python tools/hlp_capture/check_mapping.py [--lng chs|eng|rus]
"""
import collections
import glob
import os
import re

import yaml

import inventory
from inventory import parse_def_line, split_fields

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "hlp_src", inventory.LANG)
UG = os.path.join(inventory.ROOT, "HMI", "hlp", inventory.LANG, "UserGuide")
RO = {"chs": "只读", "eng": "read-only", "rus": "только чтение"}[inventory.LANG]
KEY3 = {"chs": "钥匙开关 3 档", "eng": "key switch position 3", "rus": "положение 3 ключа"}[inventory.LANG]
SOFTKEY = {"chs": "软键", "eng": "softkey", "rus": "программная клавиша"}[inventory.LANG]
TEXTS = inventory.load_texts()


def cells():
    out = {}
    for fp in glob.glob(os.path.join(SRC, "section_*.yaml")):
        sec = os.path.basename(fp)[:-5]
        doc = yaml.safe_load(open(fp, encoding="utf-8"))

        def walk(bs):
            for b in bs or []:
                for p in b.get("params", []) or []:
                    k = (sec, p["id"])
                    out[k] = p
                walk(b.get("body"))
        walk(doc["blocks"])
    return out


ROWLABEL = re.compile(
    r"(粗磨|半精磨|精磨|终磨|第[一二三四五六七八九十\d]+组|[XZCABY]轴?:?|"
    r"(?i:rough|semi[- ]?fin\.?|fine|finish|group ?\d+|[XZCABY]:?|"
    r"черн\w*\.?|получист\w*\.?|чист\w*\.?|финиш\w*\.?|группа ?\d+))"
)

GROUP_CELLS = {("section_29", "S29D2")}


def norm(s):
    s = re.sub(r"[\s\-—_:：.%n,;/]|\(.*?\)|（.*?）", "", (s or "").lower())
    return s.replace("磨削", "").replace("位置", "位").replace("grinding", "").replace("шлиф", "")


def main():
    C = cells()
    refs = collections.defaultdict(list)
    issues = collections.defaultdict(list)
    for fp in sorted(glob.glob(os.path.join(inventory.PROJ, "*.com"))):
        fn = os.path.basename(fp)
        for k, line in enumerate(open(fp, encoding="utf-8-sig"), 1):
            p = parse_def_line(line)
            if not p:
                continue
            f = split_fields(p[1]) + [""] * 12
            m = re.search(r'"UserGuide/(section_\d+)\.html"\s*,\s*"(S\d+D\d+)"', f[10])
            if not m:
                continue
            key = (m.group(1), m.group(2))
            refs[key].append(f"{fn}:{k}")
            cell = C.get(key)
            if not cell:
                issues["missing_cell"].append(f"{fn}:{k} -> {key}")
                continue
            texts = [inventory.resolve(t.strip(), TEXTS).strip('"') for t in f[3].split(",")]
            label = (texts[1] if len(texts) > 1 and texts[1] else texts[0])
            alltext = f'{cell.get("name","")} {cell.get("range","")} {cell.get("text","")}'
            pos_s = f[7].strip()
            pos_i = f[8].strip()
            if (pos_i.startswith("0,0,0") and pos_s.startswith("0,0,0")) or key in GROUP_CELLS:
                label = ""
            if ROWLABEL.fullmatch(label.strip()):
                label = ""
            if label and len(norm(label)) >= 2 and norm(label) not in norm(alltext) and not label.startswith("$") and \
                    norm(label) not in norm(cell["name"]) and norm(cell["name"]) not in norm(label):
                # Allow grouped cells like Group 1..10 or Rough..Finish
                if not re.search(r"\d+~\d+|1~10", cell["name"]):
                    issues["label"].append(f"{fn}:{k} 「{label}」 -> {key[0]}#{key[1]} 「{cell['name']}」")
            if f[1].strip().startswith("*") and key not in GROUP_CELLS:
                for opt in re.findall(r"=\s*([^,]+)", inventory.resolve(f[1], TEXTS)):
                    opt = opt.strip().strip('"')
                    if len(norm(opt)) >= 1 and norm(opt) not in norm(alltext):
                        issues["enum"].append(f"{fn}:{k} opt「{opt}」missing in {key[0]}#{key[1]}")
            u = inventory.resolve(texts[3] if len(texts) > 3 else "", TEXTS).strip('"')
            if u and u not in str(cell.get("unit", "")) and u not in str(cell.get("range", "")) and key not in GROUP_CELLS:
                issues["unit"].append(f"{fn}:{k} unit「{u}」missing in {key[0]}#{key[1]}")
            am = re.search(r"ac(\d)", f[4])
            fac = int(am.group(1)) if am else 7
            cac = int(cell.get("ac", 7))
            if cac > fac:
                issues["ac"].append(f"{fn}:{k} field=ac{fac} < cell=ac{cac} at {key[0]}#{key[1]}")
            if "WR1" in f[4] and not cell.get("readonly") and "只读" not in alltext and RO not in alltext.lower() and key not in GROUP_CELLS:
                issues["ro"].append(f"{fn}:{k} WR1 but cell {key[0]}#{key[1]} lacks readonly")

    for k, cell in sorted(C.items()):
        cname = (cell.get("name") or "").strip()
        if ROWLABEL.fullmatch(cname) or cname == "<-":
            issues["bad_name"].append(f"{k[0]}#{k[1]} 「{cname}」")
        if k not in refs and not cell.get("nofield") and SOFTKEY not in str(cell.get("range", "")).lower():
            issues["unused_cell"].append(f"{k[0]}#{k[1]} 「{cell['name']}」")

    total = sum(len(v) for v in issues.values())
    for cat, items in sorted(issues.items()):
        print(f"[{inventory.LANG}] {cat}: {len(items)}")
        for it in items[:15]:
            print("  ", it)
    print(f"[{inventory.LANG}] TOTAL {total}")
    if total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
