"""Open the built pages in headless Chrome, run the main interactions, save screenshots and report problems.
Usage: python3 -I shoot.py /home/claude/a3 [name-filter]
"""
import sys, json, pathlib
from playwright.sync_api import sync_playwright
root = pathlib.Path(sys.argv[1]); only = sys.argv[2] if len(sys.argv) > 2 else ""
page_url = (root / "public" / "index.html").as_uri(); how_url = (root / "public" / "how-claude-built-this.html").as_uri()
shots = root / "build" / "shots"; shots.mkdir(exist_ok=True)
report = {}
GEOM = """() => { const n = window.__net, svg = document.getElementById('svg').getBoundingClientRect();
  const F = n.funders, P = n.programs, out = [], overlaps = [];
  F.forEach(f => { if (f.x < f.r || f.y < f.r || f.x > svg.width - f.r || f.y > svg.height - f.r) out.push(f.id); });
  P.forEach(p => { if (p.x - p.R < 0 || p.y - p.R < 0 || p.x + p.R > svg.width || p.y + p.R > svg.height) out.push('ring ' + p.id);
                   if (p.box[0] < 0 || p.box[2] > svg.width || p.box[1] < 0 || p.box[3] > svg.height) out.push('label ' + p.id); });
  for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) {
    if (Math.hypot(P[i].x - P[j].x, P[i].y - P[j].y) < P[i].R + P[j].R + 2) overlaps.push('rings ' + P[i].id + ' / ' + P[j].id);
    const a = P[i].box, b = P[j].box; if (a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1]) overlaps.push('labels ' + P[i].id + ' / ' + P[j].id); }
  P.forEach(p => P.forEach(q => { if (p === q) return; const b = p.box, qx = Math.max(b[0], Math.min(q.x, b[2])), qy = Math.max(b[1], Math.min(q.y, b[3])); if (Math.hypot(qx - q.x, qy - q.y) < q.R) overlaps.push('label ' + p.id + ' on ring ' + q.id); }));
  const rep = F.filter(f => f.repeat); rep.forEach(f => P.forEach(p => { if (Math.hypot(f.x - p.x, f.y - p.y) < p.R + f.r) overlaps.push('repeat ' + f.id + ' in ring ' + p.id); }));
  return { w: svg.width, h: svg.height, out, overlaps, overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
           fonts: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family) }; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
    def run(name, w, hgt, scheme, touch=False):
        if only and only not in name: return
        ctx = b.new_context(viewport={"width": w, "height": hgt}, color_scheme=scheme, has_touch=touch, is_mobile=touch, device_scale_factor=2 if touch else 1)
        pg = ctx.new_page(); errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(page_url); pg.wait_for_function("window.__net !== undefined"); pg.evaluate("() => document.fonts.ready"); pg.wait_for_timeout(250)
        r = {"geom": pg.evaluate(GEOM)}
        pg.screenshot(path=str(shots / f"{name}-1-top.png"))
        net = pg.locator("section[aria-labelledby=neth]")
        net.scroll_into_view_if_needed(); net.screenshot(path=str(shots / f"{name}-2-network.png"))
        pg.select_option("#program", "mosaic-network-and-fund"); pg.wait_for_timeout(150)
        net.screenshot(path=str(shots / f"{name}-3-program.png")); r["program_h3"] = pg.inner_text("#panel h3")
        pg.select_option("#program", "")
        pg.evaluate("() => document.getElementById('svg').scrollIntoView({block: 'start'})"); pg.wait_for_timeout(120)
        pos = pg.evaluate("() => { const f = window.__net.funders.find(f => f.id === 'Hewlett Foundation'); const r = document.getElementById('svg').getBoundingClientRect(); return [r.left + f.x, r.top + f.y]; }")
        if touch: pg.touchscreen.tap(pos[0], pos[1])
        else: pg.mouse.click(pos[0], pos[1])
        pg.wait_for_timeout(150); r["funder_h3"] = pg.inner_text("#panel h3"); r["funder_h4"] = [t for t in pg.locator("#panel h4").all_inner_texts() if "Shares" in t][:1]
        pg.screenshot(path=str(shots / f"{name}-4-funder.png"))
        # click a ring's name
        pg.evaluate("() => document.getElementById('svg').scrollIntoView({block: 'start'})"); pg.wait_for_timeout(120)
        pos2 = pg.evaluate("() => { const p = window.__net.programs.find(p => p.id === 'artist-relief'); const r = document.getElementById('svg').getBoundingClientRect(); return [r.left + (p.box[0] + p.box[2]) / 2, r.top + (p.box[1] + p.box[3]) / 2]; }")
        if touch: pg.touchscreen.tap(pos2[0], pos2[1])
        else: pg.mouse.click(pos2[0], pos2[1])
        pg.wait_for_timeout(150); r["ring_name_click_h3"] = pg.inner_text("#panel h3")
        pg.click("#reset"); pg.wait_for_timeout(350)
        pg.evaluate("() => { const y = document.getElementById('year'); y.value = 2020; y.dispatchEvent(new Event('input')); }")
        pg.click(".chip[data-area='Environment']"); pg.wait_for_timeout(150); r["filtered_status"] = pg.inner_text("#status")
        net.screenshot(path=str(shots / f"{name}-5-filtered.png"))
        pg.click("#reset"); pg.wait_for_timeout(350); pg.click("#zin"); pg.click("#zin"); pg.wait_for_timeout(500)
        net.screenshot(path=str(shots / f"{name}-6-zoom.png")); pg.click("#reset"); pg.wait_for_timeout(350)
        prog = pg.locator("section[aria-labelledby=progh]"); prog.scroll_into_view_if_needed(); pg.wait_for_timeout(100)
        pg.screenshot(path=str(shots / f"{name}-7-programs.png"))
        pg.locator("section.cannot").scroll_into_view_if_needed(); pg.wait_for_timeout(100); pg.screenshot(path=str(shots / f"{name}-8-cannot.png"))
        r["errors"] = errs
        pg.goto(how_url); pg.evaluate("() => document.fonts.ready"); pg.wait_for_timeout(200)
        pg.screenshot(path=str(shots / f"{name}-9-how-top.png"))
        pg.locator("#s3").scroll_into_view_if_needed(); pg.wait_for_timeout(100); pg.screenshot(path=str(shots / f"{name}-10-how-prompts.png"))
        r["how_overflowX"] = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth"); r["how_errors"] = errs[len(r["errors"]):]
        report[name] = r; ctx.close()
    run("desk-light", 1280, 900, "light"); run("desk-dark", 1280, 900, "dark")
    run("phone-light", 390, 844, "light", touch=True); run("phone-dark", 390, 844, "dark", touch=True)
    b.close()
print(json.dumps(report, indent=1))
