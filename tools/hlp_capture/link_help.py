"""Attach/relink HMI help links in HMI/proj/*.com for MK6120.

Uses Mask-to-section mapping + YAML `var` + label rules to link visible DEF controls to
`"UserGuide/section_N.html","SnDm"`. Only the help field (11th field) inside DEF(...) is modified;
every other character on the line stays byte-identical.

Usage:
  python tools/hlp_capture/link_help.py [--relink-all] [--write]
"""
import argparse
import collections
import glob
import os
import re

import yaml

import inventory
from inventory import PROJ, parse_def_line, split_fields

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "hlp_src", "chs")
HLP = os.path.join(inventory.ROOT, "HMI", "hlp", "chs", "UserGuide")

# (file, mask) -> section_N (when a file spans multiple sections)
FILE_MASK_SECTION = {
    ("a_custom.com", ""): "section_1",
    ("a_info.com", "Mask0"): "section_1",
    ("a_grind.com", "Mask51"): "section_2",
    ("a_grind.com", "Mask1"): "section_3",
    ("a_grind.com", "Mask4"): "section_4",
    ("a_grind.com", "Mask6"): "section_5",
    ("a_grind.com", "Mask5"): "section_6",
    ("a_grind.com", "Mask3"): "section_7",
    ("a_grind.com", "Mask7"): "section_8",
    ("a_grind.com", "Mask8"): "section_9",
    ("a_grind.com", "Mask9"): "section_10",
    ("a_grind.com", "Mask10"): "section_11",
    ("a_grind.com", "Mask11"): "section_12",
    ("a_process.com", "Mask2"): "section_13",
    ("a_process.com", "Mask29"): "section_13",
    ("a_process.com", "Mask30"): "section_13",
    ("a_process.com", "Mask3"): "section_14",
    ("a_process.com", "Mask4"): "section_14",
    ("a_process.com", "Mask5"): "section_15",
    ("a_process.com", "Mask6"): "section_16",
    ("a_process.com", "Mask7"): "section_17",
    ("a_process.com", "Mask8"): "section_18",
    ("a_process.com", "Mask9"): "section_19",
    ("a_process.com", "Mask10"): "section_19",
    ("a_dress.com", "Mask3"): "section_20",
    ("a_dressware.com", "Mask12"): "section_21",
    ("a_dressware.com", "Mask16"): "section_22",
    ("a_dressware.com", "Mask20"): "section_23",
    ("a_dress_data.com", "Mask1"): "section_24",
    ("a_dress_data.com", "Mask2"): "section_24",
    ("a_auto.com", "Mask21"): "section_25",
    ("a_auto.com", "Mask50"): "section_25",
    ("a_auto.com", "Mask51"): "section_25",
    ("a_grind_pos.com", "Mask1"): "section_26",
    ("a_grind_pos.com", "Mask2"): "section_26",
    ("a_grind_pos.com", "Mask3"): "section_26",
    ("a_auto_pos.com", "Mask1"): "section_26",
    ("a_auto_pos.com", "Mask2"): "section_26",
    ("a_auto_pos.com", "Mask3"): "section_26",
    ("a_auto_pos.com", "Mask5"): "section_26",
    ("a_data.com", "Mask0"): "section_27",
    ("a_data.com", "Mask1"): "section_27",
    ("a_backup_restore.com", "Mask0"): "section_28",
    ("a_setting.com", "Mask0"): "section_29",
    ("a_setting.com", "Mask1"): "section_29",
    ("a_setting.com", "Mask2"): "section_29",
}

# Fallback label rules for controls without NC variable: (file, mask_or_None, regex, sec, aid)
LABEL_RULES = [
    ("a_setting.com", "Mask0", r"口令验证", "section_29", "S29D1"),
    ("a_grind.com", "Mask51", r"主轴负载", "section_2", "S2D9"),
    ("a_grind.com", "Mask4", r"^起点\.Z/Y$", "section_4", "S4D37"),
    ("a_grind.com", "Mask4", r"^起点\.X$", "section_4", "S4D41"),
    ("a_grind.com", "Mask6", r"^起点\.Z/Y$", "section_5", "S5D24"),
    ("a_grind.com", "Mask6", r"^起点\.X$", "section_5", "S5D28"),
    ("a_grind.com", "Mask5", r"^起点\.Z/Y$", "section_6", "S6D20"),
    ("a_grind.com", "Mask5", r"^起点\.X$", "section_6", "S6D25"),
    ("a_grind.com", "Mask3", r"^起点\.Z$", "section_7", "S7D31"),
    ("a_grind.com", "Mask3", r"^起点\.X$", "section_7", "S7D32"),
    ("a_grind.com", "Mask3", r"^起点\.Y$", "section_7", "S7D35"),
    ("a_grind.com", "Mask3", r"^起点\.Z/Y$", "section_7", "S7D38"),
    ("a_grind.com", "Mask7", r"^起点\.Z$", "section_8", "S8D31"),
    ("a_grind.com", "Mask7", r"^起点\.X$", "section_8", "S8D32"),
    ("a_grind.com", "Mask7", r"^起点\.Y$", "section_8", "S8D35"),
    ("a_grind.com", "Mask7", r"^全长齿升量$", "section_8", "S8D37"),
    ("a_grind.com", "Mask8", r"尾齿标准补偿\.Z", "section_9", "S9D17"),
    ("a_grind.com", "Mask8", r"尾齿测量补偿\.Z", "section_9", "S9D18"),
    ("a_process.com", "Mask2", r"侧面磨削量", "section_13", "S13D14"),
    ("a_process.com", "Mask29", r"底面磨削量", "section_13", "S13D25"),
    ("a_process.com", "Mask3", r"与前角差值\.Y", "section_14", "S14D13"),
    ("a_process.com", "Mask8", r"与首齿差值\.Y", "section_18", "S18D13"),
    ("a_process.com", "Mask8", r"与尾齿差值\.Y", "section_18", "S18D14"),
    ("a_process.com", "Mask10", r"底面磨削量", "section_19", "S19D22"),
]

SKIP_LABELS = {
    "---",
    "---------------------------------------",
    "-------------------------------------------",
    "↩",
    "",
    "坐标写入",
    "自动计算起点位:",
    "直径方向参数:",
    "厚度方向参数:",
    "计算直径方向基准.Z:",
    "计算厚度方向基准.Y:",
    "计算直径方向基准.Y:",
    "头架-砂轮-B轴0度:",
    "头架-砂轮-B轴90度:",
    "头架-砂轮-B轴-90度:",
    "测头-砂轮一-基准距:",
    "测头-砂轮二-基准距:",
    "校准数据-砂轮1-基准磨杆:",
    "校准数据-砂轮2-基准磨杆:",
    "校准数据-测头-A轴测量角(大于零且角度2需大于角度1):",
    "校准数据-测头1:",
    "校准数据-测头2:",
    "基础配置",
    "口令错误",
    "机床型号: MK6120",
    "出厂编号:",
    "是否确认恢复指定齿形修整数据",
    "确认恢复",
    "是否重置数据为机床默认配置?",
    "确认重置",
}


def norm_var(v):
    v = v.strip().replace("/NC/_N_NC_GD2_ACX/", "")
    m = re.fullmatch(r"\$?R\[?(\d+)\]?", v)
    if m:
        return f"R[{m.group(1)}]"
    return v


def expand(var_text):
    out = set()
    for part in re.split(r"[、/；;，,]|\s{2,}", var_text):
        part = re.sub(r"[（(].*?[）)]", " ", part).strip()
        for tok in re.findall(r"\$?[A-Z0-9_]+\[?\d*\]?(?:\s*~\s*\$?[A-Z0-9_]+\[?\d+\]?)?", part):
            m = re.fullmatch(r"\$?([A-Z0-9_]+)\[?(\d+)\]?\s*~\s*\$?([A-Z0-9_]+)\[?(\d+)\]?", tok)
            if m and m.group(1) == m.group(3):
                for i in range(int(m.group(2)), int(m.group(4)) + 1):
                    out.add(norm_var(f"{m.group(1)}[{i}]"))
            else:
                out.add(norm_var(tok.replace(" ", "")))
    return out


def load_anchors():
    by_var = collections.defaultdict(list)
    for fp in glob.glob(os.path.join(SRC, "section_*.yaml")):
        sec = os.path.basename(fp)[:-5]
        doc = yaml.safe_load(open(fp, encoding="utf-8"))

        def walk(blocks):
            for b in blocks or []:
                for p in b.get("params", []) or []:
                    if p.get("var"):
                        for v in expand(str(p["var"])):
                            by_var[v].append((sec, p["id"]))
                walk(b.get("body"))
        walk(doc.get("blocks"))
    exists = {}
    for fp in glob.glob(os.path.join(HLP, "section_*.html")):
        exists[os.path.basename(fp)[:-5]] = set(re.findall(r'name="(S\d+D\d+)"', open(fp, encoding="utf-8-sig").read()))
    return by_var, exists


def set_help(line, sec, aid):
    p = parse_def_line(line)
    _, body, _ = p
    fields = split_fields(body)
    help_txt = f'"UserGuide/{sec}.html","{aid}"'
    while len(fields) < 10:
        fields.append("")
    if len(fields) == 10:
        fields.append(help_txt)
    else:
        fields[10] = help_txt
    new_body = "/".join(fields)
    i = line.index(body)
    return line[:i] + new_body + line[i + len(body):]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--relink-all", action="store_true", help="Re-assign all controls based on current YAML")
    a = ap.parse_args()
    by_var, exists = load_anchors()
    stats = collections.Counter()
    unmatched = collections.defaultdict(list)
    for fp in sorted(glob.glob(os.path.join(PROJ, "*.com"))):
        fn = os.path.basename(fp)
        raw = open(fp, "rb").read()
        bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw.decode("utf-8-sig")
        nl = "\r\n" if "\r\n" in text else "\n"
        lines = text.split(nl)
        changed = False
        mask = ""
        for k, line in enumerate(lines):
            s = line.strip()
            mm = re.match(r"//M\((\w+)", s)
            if mm:
                mask = mm.group(1)
            p = parse_def_line(line)
            if not p:
                continue
            fields = split_fields(p[1]) + [""] * 12
            pos_s = fields[7].strip()
            pos_i = fields[8].strip()
            vis = (bool(pos_i) and not pos_i.startswith("0,0,0")) or (bool(pos_s) and not pos_s.startswith("0,0,0"))
            if not vis or "WR0" in fields[4]:
                continue
            typ = fields[0].strip()
            if typ == "" or "TYP=" in line:
                continue
            label = inventory.resolve(fields[3].split(",")[0].strip(), TEXTS).strip('"')
            varm = re.search(r'"([^"]+)"', fields[6])
            var = norm_var(varm.group(1)) if varm else ""
            if var.startswith("$AA_") or var.startswith("$AC_") or var.startswith("/Plc") or var.startswith("$A_"):
                continue
            sec = FILE_MASK_SECTION.get((fn, mask))
            cur = re.search(r'"UserGuide/(section_\d+)\.html"\s*,\s*"(S\d+D\d+)"', fields[10])
            if not a.relink_all and cur and cur.group(2) in exists.get(cur.group(1), set()):
                stats["kept"] += 1
                continue
            target = None
            cands = by_var.get(var, []) if var else []
            if cands:
                same_sec = [c for c in cands if c[0] == sec]
                target = same_sec[0] if same_sec else cands[0]
            if not target:
                for f, msk, rx, tsec, tid in LABEL_RULES:
                    if f == fn and (msk is None or msk == mask) and re.search(rx, label or p[0]):
                        target = (tsec, tid) if tsec else None
                        break
            if not target:
                if p[0] == "MAINPIC" or p[0] == "POS_INPUT_AUTO_X_LABEL" or (label.strip() in SKIP_LABELS and not var):
                    continue
                unmatched[fn].append(f"L{k + 1} [{mask}] {label or p[0]} var={var}")
                continue
            if cur and (cur.group(1), cur.group(2)) == target:
                stats["kept"] += 1
                continue
            stats["relinked" if cur else "added"] += 1
            lines[k] = set_help(line, *target)
            changed = True
        if changed and a.write:
            out = nl.join(lines)
            open(fp, "wb").write((b"\xef\xbb\xbf" if bom else b"") + out.encode("utf-8"))
    print(dict(stats))
    for fn, items in unmatched.items():
        print(f"== {fn} unmatched {len(items)}")
        for it in items[:25]:
            print("  ", it)


TEXTS = inventory.load_texts()

if __name__ == "__main__":
    main()
