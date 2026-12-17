"""Check every number shown on the two built pages against an independent recount of the data files.
Usage: python3 -I verify.py /home/claude/a3
"""
import sys, json, pathlib, re
from playwright.sync_api import sync_playwright
root = pathlib.Path(sys.argv[1])
data = json.loads((root / "data" / "programs.json").read_text(encoding="utf-8"))
hb = json.loads((root / "log" / "howbuilt.json").read_text(encoding="utf-8"))
hub = data["meta"]["hub"]; progs = data["programs"]
# independent recount (sets, not the Counter used by the build script)
members = {p["id"]: set(p["funders"]) for p in progs}
everyone = set().union(*members.values()) - {hub}
n_of = {f: sum(f in m for m in members.values()) for f in everyone}
single = {f for f, n in n_of.items() if n == 1}; rep = everyone - single
words = "zero one two three four five six seven eight nine".split()
checks = []
def ok(name, got, want): checks.append((name, got == want, got, want))
def ints(t): return [int(x) for x in re.findall(r"\d+", t)]
def num(n): return words[n] if n < 10 else str(n)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto((root / "public" / "index.html").as_uri()); pg.wait_for_function("window.__net !== undefined")
    ok("headline numbers", ints(pg.inner_text("#title")), [len(single), len(everyone)])
    takes = pg.evaluate("() => [...document.querySelectorAll('#takes li')].map(li => [li.querySelector('b').textContent, li.querySelector('span').textContent])")
    top = max(n_of.values()); tops = sorted(f for f, n in n_of.items() if n == top)
    ok("takeaway 1 figure", takes[0][0], str(len(rep)))
    ok("takeaway 1 names and count", all(t.replace(" Foundation", "") in takes[0][1] for t in tops) and words[top] in takes[0][1], True)
    area_f = {}
    for p in progs: area_f.setdefault(p["area"], set()).update(set(p["funders"]) - {hub})
    big = max(area_f, key=lambda a: len(area_f[a]))
    ok("takeaway 2 figure", takes[1][0], f"{len(area_f[big])} of {len(everyone)}")
    ok("takeaway 2 text", (big in takes[1][1]) and ints(takes[1][1]) == [sum(1 for p in progs if p['area'] == big), len(progs)], True)
    ranked = sorted(progs, key=lambda p: (-len(p["funders"]), p["name"]))[:4]
    union4 = set().union(*[set(p["funders"]) for p in ranked]) - {hub}
    ok("takeaway 3 figure", takes[2][0], f"{len(union4)} of {len(everyone)}")
    ok("takeaway 3 names", all(p["name"] in takes[2][1] for p in ranked), True)
    pf = [p["name"] for p in progs if p.get("per_funder_amounts")]
    ok("takeaway 4 figure", takes[3][0], f"{len(pf)} of {len(progs)}"); ok("takeaway 4 names", all(n in takes[3][1] for n in pf), True)
    ok("strip of marks removed", pg.locator("#strip").count(), 0)
    ok("network title numbers", ints(pg.inner_text("#neth")), [len(rep), len(everyone)])
    ok("programs title", pg.inner_text("#progh"), f"Four programs bring in {len(union4)} of the {len(everyone)} funders")
    ok("status line", pg.inner_text("#status"), f"Showing {len(everyone)} funders besides the foundation, in {len(progs)} programs.")
    ok("dots drawn", pg.locator("g.node:not(.off)").count(), len(everyone) + 1)
    ok("rings drawn", pg.locator("g.ring:not(.off)").count(), len(progs))
    ok("lines from the foundation", pg.locator("line.spoke:not(.off)").count(), len(progs))
    ok("lines from repeat funders", pg.locator("line.tie:not(.off)").count(), sum(n_of[f] for f in rep))
    geo = pg.evaluate("() => window.__net.programs.map(p => ({id: p.id, inside: window.__net.funders.filter(f => !f.isHub && !f.repeat && Math.hypot(f.x - p.x, f.y - p.y) <= p.R).map(f => f.id)}))")
    for g in geo: ok(f"ring {g['id']}: dots inside", sorted(g["inside"]), sorted(members[g["id"]] & single))
    endow = data["meta"]["endowments"]; have = {f for f in everyone if f in endow}
    sz = pg.evaluate("() => window.__net.funders.map(f => [f.id, f.endow, f.r, !!f.isHub])")
    ok("dots: endowment values match the data file", {f: e for f, e, r, hubflag in sz if e is not None}, {f: v[0] for f, v in endow.items()})
    known = [x for x in sz if x[1] is not None]
    ok("dots: size follows endowment", all((a[1] < b[1]) == (a[2] < b[2]) for a in known for b in known if a[1] != b[1]), True)
    ok("dots: hollow when no figure", pg.locator("g.node:not(.off) circle.hollow").count(), len(everyone) - len(have))
    ok("dots: one size for all without a figure", len({round(x[2], 3) for x in sz if x[1] is None}), 1)
    lw = pg.evaluate("() => [...document.querySelectorAll('line.spoke')].map(l => { const p = d3.select(l).datum(); return [p.id, p.amount_musd, parseFloat(l.style.strokeWidth), l.style.strokeDasharray || '']; })")
    amt = {p["id"]: p["amount_musd"] for p in progs}
    ok("lines: amounts match the data file", {x[0]: x[1] for x in lw}, amt)
    kn = [x for x in lw if x[1] is not None]
    ok("lines: width follows amount", all((a[1] < b[1]) == (a[2] < b[2]) for a in kn for b in kn if a[1] != b[1]), True)
    ok("lines: dotted only when no amount", sorted(x[0] for x in lw if x[3]), sorted(i for i, v in amt.items() if v is None))
    pack = pg.evaluate("() => { const n = window.__net; let outside = 0, overlap = 0; n.programs.forEach(p => { const m = n.funders.filter(f => f.home === p); m.forEach(f => { if (Math.hypot(f.x - p.x, f.y - p.y) + f.r > p.R + 0.5) outside++; }); for (let i = 0; i < m.length; i++) for (let j = i + 1; j < m.length; j++) if (Math.hypot(m[i].x - m[j].x, m[i].y - m[j].y) < m[i].r + m[j].r - 0.5) overlap++; }); return [outside, overlap]; }")
    ok("rings: every dot fully inside, none overlapping", pack, [0, 0])
    rows = pg.evaluate("() => [...document.querySelectorAll('#ptable tbody tr')].map(tr => [...tr.children].map(td => td.innerText.trim()))")
    ok("table rows", len(rows), len(progs))
    by_name = {p["name"]: p for p in progs}
    for r in rows:
        p = by_name[r[0]]
        ok(f"table {p['id']}: area", r[1], p["area"]); ok(f"table {p['id']}: year", int(r[2]), p["year"])
        ok(f"table {p['id']}: amount", r[3], p["amount_label"]); ok(f"table {p['id']}: funders", int(r[4]), len(members[p["id"]]))
        ok(f"table {p['id']}: sources", pg.locator(f"#ptable tbody tr:has(button:text-is(\"{p['name']}\")) td.srcs a").count(), len(p["sources"]))
    for p in progs:
        pg.select_option("#program", p["id"]); pg.wait_for_timeout(30)
        names = pg.evaluate("() => [...document.querySelectorAll('#panel ul li')].map(li => (li.querySelector('.n, .plain') || li).textContent.trim())")
        ok(f"panel {p['id']}: funder list", sorted(names), sorted(members[p["id"]]))
        ok(f"panel {p['id']}: highlighted dots", pg.locator("g.node:not(.off):not(.dim)").count(), len(members[p["id"]]))
        ok(f"panel {p['id']}: highlighted rings", pg.locator("g.ring.hl").count(), 1)
    pg.select_option("#program", "")
    bad = []
    for f in sorted(everyone):
        pg.evaluate("(id) => { const n = window.__net; n.state.funder = id; n.state.program = null; n.render(); }", f)
        got = int(re.search(r"Shares (\d+) program", pg.inner_text("#panel")).group(1))
        if got != n_of[f] or pg.locator("g.ring.hl").count() != n_of[f]: bad.append((f, got, n_of[f]))
    ok("funder panels and highlighted rings (all funders)", bad, [])
    pg.click("#reset"); pg.wait_for_timeout(300)
    pg.evaluate("() => { const y = document.getElementById('year'); y.value = 2020; y.dispatchEvent(new Event('input')); }")
    pg.click(".chip[data-area='Environment']"); pg.wait_for_timeout(50)
    vis = [p for p in progs if p["year"] <= 2020 and p["area"] != "Environment"]
    vf = set().union(*[set(p["funders"]) for p in vis]) - {hub}
    ok("filtered status (through 2020, no Environment)", pg.inner_text("#status"), f"Showing {len(vf)} funders besides the foundation, in {len(vis)} programs.")
    pg.click("#reset"); pg.wait_for_timeout(300)
    bubs = pg.evaluate("() => window.__net.bubbles().map(d => [d.p.id, d.p.year, d.p.funders.length, d.r, d.x])")
    ok("year chart: circles", len(bubs), len(progs))
    ok("year chart: size follows funders", all((a[2] < b[2]) == (a[3] < b[3]) for a in bubs for b in bubs if a[2] != b[2]), True)
    ok("year chart: position follows year", all((a[1] < b[1]) == (a[4] < b[4]) for a in bubs for b in bubs if a[1] != b[1]) and all(abs(a[4] - b[4]) < 1e-6 for a in bubs for b in bubs if a[1] == b[1]), True)
    ok("year chart: no circle overlaps another", pg.evaluate("() => { const B = window.__net.bubbles(); let n = 0; for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) if (Math.hypot(B[i].x - B[j].x, B[i].y - B[j].y) < B[i].r + B[j].r - 0.5) n++; return n; }"), 0)
    cant = pg.inner_text("section.cannot")
    ok("limits: per-funder amounts", f"Only {len(pf)} of the {len(progs)} programs" in cant, True)
    ok("limits: endowment count", f"Only {len(have)} of the {len(everyone)} have an endowment figure" in cant, True)
    ok("author named", data["meta"]["author"] in pg.inner_text("footer"), True)
    unc = [p["name"] for p in progs if p["check"].startswith("Uncertain")]
    ok("limits: uncertain records", (words[len(unc)].capitalize() + " records are marked uncertain") in cant and all(u in cant for u in unc), True)
    ok("link to the process page", pg.get_attribute("section.cannot .next a", "href"), "how-claude-built-this.html")
    # second page
    pg.goto((root / "public" / "how-claude-built-this.html").as_uri())
    ok("process page: prompts listed", pg.locator(".plist > li").count(), len(hb["prompts"]))
    ok("process page: headline", pg.inner_text("#title"), f"{num(len(hb['prompts']) + hb['publishing']['count']).capitalize()} prompts from a student, {len(progs)} programs checked against their sources")
    t2 = pg.evaluate("() => [...document.querySelectorAll('.takes li b')].map(b => b.textContent)")
    ok("process page: figures", t2, [str(len(hb["prompts"]) + hb["publishing"]["count"]), f"{len(progs)} of {len(progs)}", str(len(hb["changed_from_reference"])), str(len(unc))])
    ok("process page: mistakes listed", pg.locator("#s5 ~ ul li").count(), len(hb["mistakes"]))
    ok("process page: link back", pg.get_attribute(".next a", "href"), "index.html")
    b.close()
fails = [c for c in checks if not c[1]]
for c in checks: print("PASS" if c[1] else "FAIL", c[0], "" if c[1] else f"got {c[2]!r} want {c[3]!r}")
print(f"{len(checks) - len(fails)} of {len(checks)} checks pass")
sys.exit(1 if fails else 0)
