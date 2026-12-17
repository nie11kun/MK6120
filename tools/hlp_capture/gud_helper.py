"""Temporary GUD preset helper (_tmp_gud_helper) for MK6120 SinuTrain captures.

Builds tools/vm_bridge/packages/_tmp_gud_helper/oem/sinumerik/hmi/proj/a_info.com:
an override of the factory-info page (never captured) whose softkeys write 1-based ACX presets
so all captured .com files stay 100% original. Remove afterwards via import_mk6120.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "vm_bridge", "packages", "_tmp_gud_helper", "oem", "sinumerik", "hmi", "proj")

# MK6120 config & mode switches (HMI 1-based ACX indices)
PRESETS = {
    "VS1": ("默认平面", [("LADAO[257]", 0), ("LADAO[220]", 0), ("LADAO[38]", 0), ("DRESSER[1]", 1),
                        ("LADAO[499]", 0), ("LADAO[501]", 0), ("LADAO[502]", 0), ("LADAO[254]", 0),
                        ("LADAO[201]", 0), ("LADAO[215]", 0), ("DRESSER[140]", 0), ("BR_MSG", "")]),
    "VS2": ("圆拉刀", [("LADAO[257]", 1), ("LADAO[220]", 1)]),
    "VS3": ("外插补+CNC", [("DRESSER[1]", 1), ("DRESSER[140]", 1), ("LADAO[201]", 1)]),
    "VS4": ("滚压修整", [("DRESSER[1]", 4)]),
    "VS5": ("金刚笔", [("DRESSER[1]", 6)]),
    "VS6": ("双测头+左后", [("LADAO[499]", 1), ("LADAO[501]", 1), ("LADAO[502]", 1)]),
    "VS7": ("前角工序", [("LADAO[38]", 0), ("LADAO[19]", 0)]),
    "VS8": ("通磨工序", [("LADAO[38]", 1)]),
    "HS1": ("平刃后角", [("LADAO[38]", 2)]),
    "HS2": ("铲背工序", [("LADAO[38]", 3)]),
    "HS3": ("齿背工序", [("LADAO[38]", 4)]),
    "HS4": ("齿端平面", [("LADAO[38]", 5)]),
    "HS5": ("吸铁台面", [("LADAO[38]", 6)]),
    "HS6": ("内圆加工", [("LADAO[38]", 7)]),
    "HS7": ("螺旋槽", [("LADAO[38]", 8)]),
}


def build():
    names = {}
    lines = [";**********************_tmp_gud_helper (MK6120 capture only)**********************",
             '//M(Mask0/"MK6120 GUD HELPER"//)', ""]
    for _, items in PRESETS.values():
        for var, val in items:
            if var not in names:
                n = f"PV{len(names)}"
                names[var] = n
                i = len(names) - 1
                vtype = "S" if isinstance(val, str) else "I"
                lines.append(f'\tDEF {n}=({vtype}///"{var}","{var}",,/WR2,ac7//"/NC/_N_NC_GD2_ACX/{var}"'
                             f'/{10 + (i // 12) * 170},{140 + (i % 12) * 18},100/{110 + (i // 12) * 170},'
                             f'{140 + (i % 12) * 18},40/);')
    lines.append('\tDEF MSG=(S////WR1,ac7///0,0,0/20,20,500/);')
    lines.append("")
    lines.append('\tHS8=("返回",ac7,se1);')
    for k, (title, _) in PRESETS.items():
        lines.append(f'\t{k}=("{title}",ac7,se1);')
    lines += ["", "\tPRESS(HS8)", "\t\tEXIT", "\tEND_PRESS"]
    for k, (title, items) in PRESETS.items():
        lines.append(f"\tPRESS({k})")
        for var, v in items:
            rhs = f'"{v}"' if isinstance(v, str) else str(v)
            lines.append(f"\t\t{names[var]}.VAL={rhs}")
        lines.append(f'\t\tMSG.VAL="{title} OK"')
        lines.append("\tEND_PRESS")
    lines += ["", "//END", ""]
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "a_info.com"), "w", encoding="utf-8", newline="\r\n") as f:
        f.write("\n".join(lines))
    print("built", os.path.join(OUT, "a_info.com"), len(names), "vars")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "build":
        build()
