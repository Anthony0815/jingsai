# -*- coding: utf-8 -*-
"""README 补充 + push_via_api.ps1 过滤垃圾文件。"""
from pathlib import Path

ROOT = Path(r"D:\大肥鱼\jingsai")

# 1) push 过滤
p = ROOT / "tools" / "push_via_api.ps1"
t = p.read_text(encoding="utf-8")
old = '    $rel -notmatch "^aliyun-fc/.*\\.zip$" -and $rel -notmatch "\\.zip$"'
new = ('    $rel -notmatch "^aliyun-fc/.*\\.zip$" -and $rel -notmatch "\\.zip$" -and\n'
       '    $rel -notmatch "\\.tmpdir/" -and $rel -notmatch "(^|/)_" -and $rel -notmatch "\\.tmp$"')
if old in t and "notmatch \"(^|/)_\"" not in t:
    t = t.replace(old, new, 1)
    p.write_text(t, encoding="utf-8")
    print("push 过滤已更新")
else:
    print("push 过滤无需改动（已处理或未匹配）")

# 2) README
r = ROOT / "README.md"
txt = r.read_text(encoding="utf-8")
if "## 十、本机守卫" not in txt:
    txt += """
## 十、本机守卫（自愈脚本）

计划任务与开机补跑不再直接调用项目里的脚本，而是调用 `%LOCALAPPDATA%\\LN-CXCY\\guard.ps1`：

- 每次运行先检查 `D:\\大肥鱼\\jingsai\\scraper\\scrape.py` 与 `每日同步并推送.ps1` 是否存在；
- 只要项目目录被删或残缺，就从 GitHub 拉取 main 的整包 zipball 解压回 `D:\\大肥鱼\\jingsai`，再继续当次同步；
- 守卫日志写在 `%LOCALAPPDATA%\\LN-CXCY\\guard.log`，不在项目目录内，所以删项目也不丢；
- 令牌优先读环境变量 `GH_TOKEN`，其次 `git credential fill`，最后读 `%LOCALAPPDATA%\\LN-CXCY\\gh_token.txt`；
- 同名互斥锁防止 08:00 任务与开机补跑同时跑。

安装/重建守卫：`powershell -NoProfile -ExecutionPolicy Bypass -File tools\\install_guard.ps1`
（会覆盖 `%LOCALAPPDATA%\\LN-CXCY\\guard.ps1`、重写启动项 `开机补跑.vbs`、重注册两个每日任务）。

页面侧新增：任一来源状态为「沿用缓存」时，状态栏下方会显示黄色提示条，列出这些来源与条数，并提示点「立即更新」重试。
"""
    r.write_text(txt, encoding="utf-8")
    print("README 已追加守卫说明")
else:
    print("README 已有守卫说明")
