# -*- coding: utf-8 -*-
"""检查陈旧来源横幅是否显示。"""
import re
from pathlib import Path

h = Path(r"D:\大肥鱼\jingsai\shots\dom_check.txt").read_text(encoding="utf-8")
tag = re.search(r'<div[^>]*id="staleBanner"[^>]*>', h)
m = re.search(r'<div[^>]*id="staleBanner"[^>]*>(.*?)</div>', h, re.S)
print("banner tag:", tag.group(0) if tag else "NOT FOUND")
print("hidden:", (" hidden" in tag.group(0)) if tag else "-")
print("text:", (m.group(1).strip()[:200] if m else "EMPTY"))
