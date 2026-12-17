"""Self-review audit for the MK6120 HMI help (chs/eng/rus).

Checks:
  1. every .com help link points to an existing section file + anchor
  2. every <a href="section_x.html#Sy"> inside the help points to an existing anchor
  3. every referenced image exists (unless --skip-imgs); lists orphan images
  4. no internal variable names (ARRAY[n]), .SPF filenames, or password-formula leaks
  5. index.html / user_guide.xml entries point to existing files
  6. red-framed images have captions in img_caps.yaml
Usage: python tools/hlp_capture/audit_hlp.py [--lng chs|eng|rus] [--skip-imgs] [--delete-orphans]
"""
import argparse
import glob
import os
import re

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
import inventory

HLP = os.path.join(inventory.ROOT, "HMI", "hlp", inventory.LANG)
UG = os.path.join(HLP, "UserGuide")
IMG = os.path.join(UG, "resources", "img")

LEAK_RE = re.compile(
    r"\b(?:INI|TECHNOLOGY|PROCESS|DRESSER|TOOL_SET|SHAPE_MODEL|GRIND|RING|WORK|WHEEL|SCREW_TAP|SERVICE_LIFE|"
    r"LADAO|TECH_ADDED|GEAR_1|MEASURE_RESULT|GRIND_RESULT|SHAPE_INFO|HISTORY_PROCESS_NO|CUR_SHAPE)\[\d+\]|"
    r"\b[A-Z0-9_]+\.SPF\b|HMI ?= ?NC|0-based|1-based|CALC_FLOOR|SQRT\(|PASSWD_SOURCE",
    re.I,
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-imgs", action="store_true")
    ap.add_argument("--delete-orphans", action="store_true")
    a = ap.parse_args()
    errors = []
    pages = {os.path.basename(p): open(p, encoding="utf-8-sig").read() for p in glob.glob(os.path.join(UG, "*.html"))}
    anchors = {f: set(re.findall(r'name="(S\d+D\d+)"', t)) for f, t in pages.items()}

    # 1 .com links
    n = 0
    for fp in glob.glob(os.path.join(inventory.PROJ, "*.com")):
        for k, line in enumerate(open(fp, encoding="utf-8-sig"), 1):
            if line.lstrip().startswith(";"):
                continue
            for sec, aid in re.findall(r'"UserGuide/(section_\d+\.html)"\s*,\s*"(S\d+D\d+)"', line):
                n += 1
                if aid not in anchors.get(sec, set()):
                    errors.append(f"[com-link] {os.path.basename(fp)}:{k} -> {sec}#{aid} missing")
    print(f"[{inventory.LANG}] com help links checked: {n}")

    # 2 internal links, images, leaks
    used_imgs = set()
    xml_p = os.path.join(HLP, "user_guide.xml")
    sources = list(pages.items()) + [("user_guide.xml", open(xml_p, encoding="utf-8").read())]
    for f, t in sources:
        for href, aid in re.findall(r'href="(section_\d+\.html)(?:#(S\d+D\d+))?"', t):
            if href not in pages:
                errors.append(f"[link] {f} -> {href} missing")
            elif aid and aid not in anchors[href]:
                errors.append(f"[link] {f} -> {href}#{aid} missing")
        for ref in re.findall(r'ref ?="(section_\d+\.html)"', t):
            if ref not in pages:
                errors.append(f"[toc] {f} -> {ref} missing")
        for src in re.findall(r'<img src="resources/img/([^"]+)"', t):
            used_imgs.add(src)
            if not a.skip_imgs and not os.path.exists(os.path.join(IMG, src)):
                errors.append(f"[img] {f}: missing {src}")
        body = re.sub(r"<!--.*?-->", "", t, flags=re.S)
        body = re.sub(r"<[^>]+>", " ", body)
        for leak in LEAK_RE.findall(body):
            errors.append(f"[leak] {f}: {leak}")

    # 3 red-framed screenshot captions
    capp = os.path.join(HERE, "hlp_src", inventory.LANG, "img_caps.yaml")
    caps = yaml.safe_load(open(capp, encoding="utf-8")) or {} if os.path.exists(capp) else {}
    try:
        import install_images
        for name in install_images.FRAMES:
            if name + ".png" in used_imgs and name + ".png" not in caps:
                errors.append(f"[frame] {name}.png has red frames but no caption in img_caps.yaml")
    except ImportError:
        pass

    os.makedirs(IMG, exist_ok=True)
    orphans = sorted(set(os.listdir(IMG)) - used_imgs)
    print(f"images referenced: {len(used_imgs)}, orphans: {len(orphans)}")
    if a.delete_orphans:
        for o in orphans:
            os.remove(os.path.join(IMG, o))
        print("deleted orphans")
    for e in errors:
        print(e)
    print("ALL HLP AUDITS PASSED" if not errors else f"{len(errors)} problems")
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
