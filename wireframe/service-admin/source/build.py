import json, re, sys, html
src, out = sys.argv[1], sys.argv[2]
canvas = json.load(open(f"{src}/canvas.json", encoding="utf-8"))
screens = []
for f in canvas["order"]:
    t = open(f"{src}/{f}", encoding="utf-8").read()
    body = t.split("</helmet>", 1)[1].split("</x-dc>", 1)[0]
    body = re.sub(r'<sc-for list="\{\{\s*(.*?)\s*\}\}" as="(\w+)"[^>]*>', r'<template data-for="\1" data-as="\2">', body)
    body = body.replace("</sc-for>", "</template>")
    body = re.sub(r'<sc-if value="\{\{\s*(.*?)\s*\}\}"[^>]*>', r'<template data-if="\1">', body)
    body = body.replace("</sc-if>", "</template>")
    script = re.search(r'data-dc-script[^>]*>(.*?)</script>', t, re.S).group(1)
    name = f.replace(".dc.html", "")
    screens.append((name, canvas["boards"][f]["title"], body, script))
memo = canvas["notes"]["memo"]["text"]
heading = canvas["notes"]["heading"]["text"]

tabs = "".join(f'<button type="button" class="wf-tab" data-go="{n}">{html.escape(ti)}</button>' for n, ti, _, _ in screens)
tpls = "".join(f'<template id="tpl-{n}">{b}</template>\n' for n, _, b, _ in screens)
classes = ",\n".join(f'"{n}": (function(){{ {s} return Component; }})()' for n, _, _, s in screens)

page = f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>서비스 관리자 와이어프레임</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap">
<style>
body{{margin:0;background:#F4F4F2;font-family:'Noto Sans KR',system-ui,sans-serif;color:#1F1F1E}}
a{{color:#2F5BD3}}a:hover{{color:#1E3F9E}}
.wf-bar{{position:sticky;top:0;z-index:10;background:#1F1F1E;color:#FFF;padding:10px 16px;display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center}}
.wf-bar h1{{margin:0;font-size:14px;font-weight:700;flex:1 1 280px}}
.wf-tabs{{display:flex;flex-wrap:wrap;gap:6px}}
.wf-tab{{min-height:32px;padding:0 12px;border:1px solid #5F5F5B;border-radius:999px;background:transparent;color:#FFF;font:inherit;font-size:12px;cursor:pointer}}
.wf-tab[aria-current="true"]{{background:#FFF;color:#1F1F1E;border-color:#FFF;font-weight:700}}
.wf-memo{{background:#FFF7ED;border-bottom:1px solid #F3C99A;color:#8A3B00;font-size:12px;line-height:1.7;padding:8px 16px;white-space:pre-line}}
.wf-memo summary{{cursor:pointer;font-weight:700}}
#wf-screen{{position:relative}}
</style>
</head>
<body>
<div class="wf-bar"><h1>{html.escape(heading)}</h1><nav class="wf-tabs" aria-label="화면 선택">{tabs}</nav></div>
<details class="wf-memo"><summary>읽는 법</summary>{html.escape(memo)}</details>
<div id="wf-screen"></div>
{tpls}
<script>
class DCLogic {{
  constructor(props) {{ this.props = props || {{}}; this.state = {{}}; }}
  setState(p) {{ Object.assign(this.state, p); render(); }}
  renderVals() {{ return {{}}; }}
}}
const Classes = {{
{classes}
}};
const instances = {{}};
let current = location.hash.slice(1) in Classes ? location.hash.slice(1) : {json.dumps(screens[0][0])};
function ev(expr, scope) {{ return new Function('s', 'with(s){{return (' + expr + ')}}')(scope); }}
function interp(str, scope) {{
  const whole = str.match(/^\\s*\\{{\\{{\\s*(.*?)\\s*\\}}\\}}\\s*$/);
  if (whole) return ev(whole[1], scope);
  return str.replace(/\\{{\\{{\\s*(.*?)\\s*\\}}\\}}/g, (_, e) => ev(e, scope));
}}
function build(nodes, scope, parent) {{
  for (const n of nodes) {{
    if (n.nodeType === 3) {{ parent.appendChild(document.createTextNode(interp(n.nodeValue, scope))); continue; }}
    if (n.nodeType !== 1) continue;
    if (n.tagName === 'TEMPLATE' && n.dataset.for) {{
      for (const item of ev(n.dataset.for, scope)) build(n.content.childNodes, Object.assign({{}}, scope, {{[n.dataset.as]: item}}), parent);
      continue;
    }}
    if (n.tagName === 'TEMPLATE' && n.dataset.if) {{ if (ev(n.dataset.if, scope)) build(n.content.childNodes, scope, parent); continue; }}
    const el = document.createElementNS(n.namespaceURI, n.tagName.toLowerCase());
    for (const a of n.attributes) {{
      const v = a.value.includes('{{{{') ? interp(a.value, scope) : a.value;
      if (a.name === 'onclick') {{ if (typeof v === 'function') el.addEventListener('click', v); continue; }}
      el.setAttribute(a.name, String(v));
    }}
    build(n.childNodes, scope, el);
    parent.appendChild(el);
  }}
}}
function render() {{
  if (!instances[current]) instances[current] = new Classes[current]({{}});
  const root = document.getElementById('wf-screen');
  root.textContent = '';
  build(document.getElementById('tpl-' + current).content.childNodes, instances[current].renderVals(), root);
  document.querySelectorAll('.wf-tab').forEach(b => b.setAttribute('aria-current', String(b.dataset.go === current)));
}}
function go(name) {{ if (!(name in Classes)) return; current = name; history.replaceState(null, '', '#' + name); render(); window.scrollTo(0, 0); }}
document.addEventListener('click', e => {{
  const tab = e.target.closest('[data-go]');
  if (tab) {{ go(tab.dataset.go); return; }}
  const a = e.target.closest('a[href]');
  if (!a) return;
  const m = a.getAttribute('href').match(/^(\\w+)\\.dc\\.html$/);
  if (m) {{ e.preventDefault(); go(m[1]); }}
  else if (a.getAttribute('href') === '#') e.preventDefault();
}});
document.addEventListener('submit', e => e.preventDefault());
render();
</script>
</body>
</html>
'''
open(out, "w", encoding="utf-8").write(page)
print("ok", len(page))
