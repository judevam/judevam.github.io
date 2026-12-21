#!/usr/bin/env python3
"""Creates projects/<slug>/ from the template.   Usage: python new_project.py "My Project Title" """
import re, shutil, subprocess, sys, os
from pathlib import Path

ROOT = Path(__file__).parent
title = " ".join(sys.argv[1:]).strip() or input("Project title: ").strip()
slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
dest = ROOT / "projects" / slug
if dest.exists():
    sys.exit(f"projects/{slug} already exists.")
dest.mkdir(parents=True)
tpl = (ROOT / "projects" / "_TEMPLATE" / "project.md").read_text(encoding="utf-8")
(dest / "project.md").write_text(tpl.replace("My Project Title", title, 1), encoding="utf-8")
print(f"Created {dest}\n1) Drop photos/videos in that folder\n2) Edit project.md\n3) Double-click update.bat")
if os.name == "nt":
    os.startfile(dest)
