# -*- coding: utf-8 -*-
"""push_via_api.ps1：去掉「保留远端旧文件」逻辑，让本地删除能真正同步到仓库。"""
from pathlib import Path

p = Path(r"D:\大肥鱼\jingsai\tools\push_via_api.ps1")
t = p.read_text(encoding="utf-8")

old_preserve = """$baseEntries = @{}
try {
  $bt = Invoke-RestMethod "$api/git/trees/$($baseTree)?recursive=1" -Headers $headers
  foreach ($e in $bt.tree) { if ($e.type -eq "blob") { $baseEntries[$e.path] = $e } }
} catch { }
$localPaths = @{}
foreach ($e in $entries) { $localPaths[$e.path] = $true }
foreach ($k in $baseEntries.Keys) {
  if (-not $localPaths.ContainsKey($k)) {
    $e = $baseEntries[$k]
    $entries += @{ path = $k; mode = $e.mode; type = "blob"; sha = $e.sha }
  }
}

"""
if old_preserve in t:
    t = t.replace(old_preserve, "", 1)
    print("已移除远端旧文件保留逻辑")

old_tree = '$tree = PostJson "$api/git/trees" @{ base_tree = $baseTree; tree = $entries }'
new_tree = '$tree = PostJson "$api/git/trees" @{ tree = $entries }'
if old_tree in t:
    t = t.replace(old_tree, new_tree, 1)
    print("已改为全量树（本地为准）")
else:
    print("tree 行未匹配，当前为:", [l for l in t.splitlines() if "git/trees" in l])

p.write_text(t, encoding="utf-8")
