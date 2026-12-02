#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Assembles docs/01_GLOSSARY_KR_EN.md and docs/kcna/06_KCNA_GLOSSARY.md
from the modular textbook builders.
"""

import os
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(TOOLS_DIR)
sys.path.insert(0, TOOLS_DIR)

from glossary_cka_part1 import CKA_PART_1
from glossary_cka_part2 import CKA_PART_2
from glossary_cka_part3 import CKA_PART_3
from glossary_kcna import KCNA_GLOSSARY_MD


def main():
    cka_path = os.path.join(BASE_DIR, "docs", "01_GLOSSARY_KR_EN.md")
    cka_full = CKA_PART_1.rstrip() + "\n" + CKA_PART_2.lstrip() + "\n" + CKA_PART_3.lstrip()
    with open(cka_path, "w", encoding="utf-8") as f:
        f.write(cka_full)
    print(f"Written {cka_path}: {len(cka_full):,} chars, {cka_full.count(chr(10)):,} lines")

    kcna_path = os.path.join(BASE_DIR, "docs", "kcna", "06_KCNA_GLOSSARY.md")
    with open(kcna_path, "w", encoding="utf-8") as f:
        f.write(KCNA_GLOSSARY_MD.strip() + "\n")
    print(f"Written {kcna_path}: {len(KCNA_GLOSSARY_MD):,} chars, {KCNA_GLOSSARY_MD.count(chr(10)):,} lines")


if __name__ == "__main__":
    main()
