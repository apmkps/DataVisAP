"""Build public/index.html and public/how-claude-built-this.html.
Every number in the page text is computed here from data/programs.json or log/howbuilt.json; nothing is typed by hand.
Usage: python3 -I build_site.py /home/claude/a3
"""
import json, sys, pathlib, datetime, collections, html

root = pathlib.Path(sys.argv[1])
data = json.loads((root / "data" / "programs.json").read_text(encoding="utf-8"))
hub = data["meta"]["hub"]
progs = data["programs"]
UPDATED = datetime.date(2026, 12, 17)

# ---- integrity checks on the data file itself --------------------------------------------------
ids = [p["id"] for p in progs]
assert len(ids) == len(set(ids)), "duplicate program id"
for p in progs:
    assert p["area"] in data["meta"]["areas"], (p["id"], p["area"])
    assert p["funders"][0] == hub, (p["id"], "hub must be listed first")
    assert len(p["funders"]) == len(set(p["funders"])), (p["id"], "duplicate funder")
    assert p["sources"] and all(s["url"].startswith("https://") for s in p["sources"]), p["id"]

WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
def num(n): return WORDS[n] if n < 10 else str(n)
def join(names): return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
def short(name): return name.replace(" Foundation", "")
def nice(dt): return dt.strftime("%b. ") + str(dt.day) + dt.strftime(", %Y")
def esc(t): return html.escape(t, quote=True)

count = collections.Counter(f for p in progs for f in p["funders"] if f != hub)
n_prog, n_fund = len(progs), len(count)
single = sum(1 for c in count.values() if c == 1)
repeat = n_fund - single
top_n = max(count.values())
top = sorted(f for f, c in count.items() if c == top_n)
by_k = sorted(collections.Counter(count.values()).items())
area_f = {a: {f for p in progs if p["area"] == a for f in p["funders"] if f != hub} for a in data["meta"]["areas"]}
big_area = max(area_f, key=lambda a: len(area_f[a]))
big_area_progs = sum(1 for p in progs if p["area"] == big_area)
ranked = sorted(progs, key=lambda p: (-len(p["funders"]), p["name"]))
top4 = ranked[:4]
top4_union = set().union(*[set(p["funders"]) for p in top4]) - {hub}
per_funder = [p["name"] for p in progs if p.get("per_funder_amounts")]
uncertain = [p["name"] for p in progs if p["check"].startswith("Uncertain")]
checked = nice(datetime.date.fromisoformat(data["meta"]["checked_on"]))
y0, y1 = min(p["year"] for p in progs), max(p["year"] for p in progs)

h1 = f"{single} of the Doris Duke Foundation\u2019s {n_fund} co-funders share just one program with it"
takes = [
    (str(repeat), f"funders appear in more than one program. {join([short(t) for t in top])} are in {num(top_n)} each."),
    (f"{len(area_f[big_area])} of {n_fund}", f"funders are in {big_area} programs, which are {big_area_progs} of the {n_prog}."),
    (f"{len(top4_union)} of {n_fund}", f"come in through {num(len(top4))} programs: {join([p['name'] for p in top4])}."),
    (f"{len(per_funder)} of {n_prog}", f"programs has a source that says what each funder gave: {join(per_funder)}."),
]
takes_html = "".join(f"<li><b>{esc(a)}</b><span>{esc(b)}</span></li>" for a, b in takes)
strip_alt = f"{n_fund} funders: " + ", ".join(f"{n} share{'s' if n == 1 else ''} {num(k)} program{'s' if k > 1 else ''} with the foundation" for k, n in by_k) + "."
src = f"Source: the {n_prog} program sources listed in the table, checked {checked}. The data has no geographic variable."
net_title = f"Only {repeat} of the {n_fund} funders appear in more than one program"
prog_title = f"{num(len(top4)).capitalize()} programs bring in {len(top4_union)} of the {n_fund} funders"
bub_alt = f"The {n_prog} programs by year, {y0} to {y1}, each sized by its number of funders."
start = data["meta"]["starting_list"]
endow = data["meta"]["endowments"]; n_endow = sum(1 for f in count if f in endow)
author = data["meta"]["author"]
cannot = [
    f"How much each funder gave. Only {len(per_funder)} of the {n_prog} programs has a source that states it ({join(per_funder)}). A thick line means a large program, not a large gift.",
    "Which program is really bigger. The amounts behind the line widths measure different things: a pledge, a goal, a first round of grants, a running total.",
    f"The size of most funders. Only {n_endow} of the {n_fund} have an endowment figure. The figures come from the reference site and were not re-checked.",
    "Whether the funders put money into one shared pot. Some programs are pooled funds. Others, such as MAP Fund regranting and the National Dance Project, are separate grants to the same program. The diagram draws both the same way.",
    f"Whether the list is complete. It starts from the {n_prog} programs on {start['label']}; no new search for other co-funded programs was run.",
    "When each partnership began. The year is a launch, an announcement or a first report, depending on the source.",
    f"How sure each record is beyond its source. {num(len(uncertain)).capitalize()} records are marked uncertain, {join(uncertain)}; the table says why.",
    "Anything about place. The data has no geographic variable.",
]
cannot_html = "".join(f"<li>{esc(c)}</li>" for c in cannot)
prov = (f'The list of {n_prog} programs started from <a href="{esc(start["url"])}" target="_blank" rel="noopener">{esc(start["label"])}</a>. '
        "Each program's funders, year and amount were then checked against the sources linked in the table. "
        "The pages were read with an automated reader, so a wording detail can still be off; the links let anyone check. "
        "Endowment figures come from the same site and were not re-checked. "
        f"By {esc(author)}. Class assignment for DPI-851M, Harvard Kennedy School.")

tpl = (root / "build" / "template.html").read_text(encoding="utf-8")
payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
fills = {"__H1__": esc(h1), "__TAKEAWAYS__": takes_html, "__SRC__": esc(src), "__NET_TITLE__": esc(net_title),
         "__PROG_TITLE__": esc(prog_title), "__BUB_ALT__": esc(bub_alt), "__CANNOT__": cannot_html, "__PROVENANCE__": prov,
         "__CHECKED__": checked, "__UPDATED__": nice(UPDATED)}
out = tpl
for k, v in fills.items():
    assert k in out, k
    out = out.replace(k, v)
out = out.replace("__DATA__", payload)
assert "__" not in out.split('<script id="data"')[0], "unfilled placeholder"
(root / "public").mkdir(exist_ok=True)
(root / "public" / "index.html").write_text(out, encoding="utf-8")

# ---- second page: how Claude built this ----------------------------------------------------------
hb = json.loads((root / "log" / "howbuilt.json").read_text(encoding="utf-8"))
n_quoted = len(hb["prompts"]); n_pub = hb["publishing"]["count"]; n_prompts = n_quoted + n_pub; n_changed = len(hb["changed_from_reference"]); n_mist = len(hb["mistakes"])
h1b = f"{num(n_prompts).capitalize()} prompts from a student, {n_prog} programs checked against their sources"
takes_b = [
    (str(n_prompts), f"prompts from the student: {n_quoted} shown below as typed, {n_pub} summarized."),
    (f"{n_prog} of {n_prog}", "programs checked against a public source before anything was drawn."),
    (str(n_changed), f"values changed from the reference site after that check: {join(hb['changed_from_reference'])}."),
    (str(len(uncertain)), f"records marked uncertain instead of resolved: {join(uncertain)}."),
]
steps = "".join(f"<li><b>{esc(a)}</b><span>{esc(b)}</span></li>" for a, b in hb["steps"])
tools = "".join(f"<dt>{esc(a)}</dt><dd>{esc(b)}</dd>" for a, b in hb["tools"])
methods = "".join(f"<dt>{esc(a)}</dt><dd>{esc(b)}</dd>" for a, b in hb["methods"])
def prompt_li(x):
    parts = [f'<p class="when">{esc(x["t"])}</p><div>', f'<blockquote lang="es">{esc(x["text"])}</blockquote>']
    if x.get("en"): parts.append(f'<p class="en">In English: {esc(x["en"])}</p>')
    if x.get("attach"): parts.append(f'<p class="att">{esc(x["attach"])}</p>')
    if x.get("long"): parts.append(f'<details><summary>Show the full brief as the student sent it</summary><pre lang="es">{esc(x["long"])}</pre></details>')
    parts.append(f'<p class="did"><b>What Claude did.</b> {esc(x["did"])}</p></div>')
    return "<li>" + "".join(parts) + "</li>"
tplb = (root / "build" / "howbuilt.template.html").read_text(encoding="utf-8")
fills_b = {"__H1__": esc(h1b), "__TAKEAWAYS__": "".join(f"<li><b>{esc(a)}</b><span>{esc(b)}</span></li>" for a, b in takes_b),
           "__STEPS__": steps, "__TOOLS__": tools, "__METHODS__": methods,
           "__PROMPT_TITLE__": esc(f"The {num(n_quoted)} prompts about data and design, in order"), "__PUBNOTE__": esc(hb["publishing"]["note"]),
           "__PROMPTS__": "".join(prompt_li(x) for x in hb["prompts"]),
           "__MISTAKE_TITLE__": esc(f"{num(n_mist).capitalize()} mistakes and surprises, and how each was caught"),
           "__MISTAKES__": "".join(f"<li>{esc(m)}</li>" for m in hb["mistakes"]),
           "__LIMITS__": "".join(f"<li>{esc(m)}</li>" for m in hb["limits"]), "__UPDATED__": nice(UPDATED), "__AUTHOR__": esc(author)}
outb = tplb
for k, v in fills_b.items():
    assert k in outb, k
    outb = outb.replace(k, v)
assert "__" not in outb, "unfilled placeholder in how-built page"
(root / "public" / "how-claude-built-this.html").write_text(outb, encoding="utf-8")

stats = {"programs": n_prog, "funders_besides_hub": n_fund, "single": single, "repeat": repeat, "top_n": top_n, "top": top,
         "by_count": dict(by_k), "area_funders": {a: len(s) for a, s in area_f.items()}, "top4": [p["name"] for p in top4],
         "top4_union": len(top4_union), "per_funder": per_funder, "uncertain": uncertain, "prompts": n_prompts}
(root / "build" / "stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
print("built index", len(out), "bytes; how-built", len(outb), "bytes")
print(h1); [print(" -", a, "|", b) for a, b in takes]; print(net_title); print(prog_title); print(h1b)
