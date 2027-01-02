# -*- coding: utf-8 -*-
"""优化批次：页面陈旧来源提示条 + 同步时间文案统一为 08:00/20:00。"""
from pathlib import Path

ROOT = Path(r"D:\大肥鱼\jingsai")

# ---------- 1) 模板：加横幅、改文案 ----------
tpl = ROOT / "tools" / "page_template.tpl"
t = tpl.read_text(encoding="utf-8")

old_sub = "省市教育厅与省级双创平台公开页面 · 每日 08:00 自动同步 · 标题与链接均保持官方原文"
new_sub = "省市教育厅与省级双创平台公开页面 · 每日 08:00 与 20:00 自动同步 · 标题与链接均保持官方原文"
assert old_sub in t
t = t.replace(old_sub, new_sub)

anchor = """  </section>

  <div class="layout">"""
banner = """  </section>

  <div class="stale-banner" id="staleBanner" role="status" hidden></div>

  <div class="layout">"""
assert anchor in t
t = t.replace(anchor, banner, 1)

old_note = "云端每天 <b id=\"syncHour\">08:00</b> 自动抓取一次官方页面；点右上角「<b>立即更新</b>」可当场重新抓取，无需等待。"
new_note = "云端每天 <b>08:00</b> 与 <b>20:00</b> 自动抓取官方页面；点右上角「<b>立即更新</b>」可当场重新抓取，无需等待。"
assert old_note in t
t = t.replace(old_note, new_note)

tpl.write_text(t, encoding="utf-8")
print("模板已更新")

# ---------- 2) app.js：渲染陈旧来源提示 ----------
js = ROOT / "assets" / "app.js"
j = js.read_text(encoding="utf-8")

old_el = '    sources: document.getElementById("sourceList"),'
new_el = '    sources: document.getElementById("sourceList"),\n    staleBanner: document.getElementById("staleBanner"),'
assert old_el in j
j = j.replace(old_el, new_el, 1)

j = j.replace("    if (state.data.syncHour != null) {\n      el.syncHour.textContent = pad(state.data.syncHour) + \":00\";",
              "    if (el.syncHour && state.data.syncHour != null) {\n      el.syncHour.textContent = pad(state.data.syncHour) + \":00\";", 1)

old_render = """      return '<li><span class="s-name" title="' + esc(s.name) + '">' + esc(s.name) + "</span>" +
        '<span class="' + cls + '">' + label + "</span></li>";
    }).join("");
"""
new_render = old_render + """
    renderStaleBanner(state.data.sources || []);
"""
assert old_render in j
j = j.replace(old_render, new_render, 1)

# 新增函数：放在 renderSide 之前
anchor_fn = "  function renderSide() {"
banner_fn = """  function renderStaleBanner(sources) {
    if (!el.staleBanner) return;
    var stale = sources.filter(function (s) { return s.status === "stale"; });
    if (!stale.length) {
      el.staleBanner.hidden = true;
      el.staleBanner.textContent = "";
      return;
    }
    var names = stale.map(function (s) { return s.name + "（" + (s.count || 0) + " 条）"; }).join("、");
    el.staleBanner.textContent = "有 " + stale.length + " 个来源本次没抓到新数据，显示的是上一次的内容：" + names +
      "。点右上角「立即更新」可当场重试。";
    el.staleBanner.hidden = false;
  }

"""
assert anchor_fn in j
j = j.replace(anchor_fn, banner_fn + anchor_fn, 1)
js.write_text(j, encoding="utf-8")
print("app.js 已更新")

# ---------- 3) style.css：横幅样式 ----------
css = ROOT / "assets" / "style.css"
c = css.read_text(encoding="utf-8")
if ".stale-banner" not in c:
    c += """
/* 来源陈旧提示条 */
.stale-banner {
  margin: 0 0 16px;
  padding: 12px 16px;
  border: 1px solid #f2d49b;
  border-radius: 10px;
  background: #fffaf0;
  color: #7a5310;
  font-size: 13px;
  line-height: 1.75;
}
"""
    css.write_text(c, encoding="utf-8")
    print("style.css 已更新")
else:
    print("style.css 已有样式，跳过")
