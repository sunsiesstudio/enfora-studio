#!/usr/bin/env python3
"""Daily research engine for The Living Book of Hospitality.

Research → Evidence collection → Relevance assessment → Chapter matching → Proposed revision
The script never publishes. It writes evidence files and, when something is worth it, a new revision
file. The workflow then opens a pull request; merging it is the editorial approval.

Environment:
    ANTHROPIC_API_KEY   required (GitHub secret, never in the repo or the site)
    LB_MODEL            default claude-sonnet-5-6
    LB_CHAPTERS         chapters researched per run, default 2 (they rotate day by day)
    LB_MAX_SEARCHES     web searches per chapter, default 5
Writes pr-body.md (in Spanish, for the editor) when it proposes anything.
"""
import copy, datetime, glob, json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "content", "livingbook")
API = "https://api.anthropic.com/v1/messages"
MODEL = os.environ.get("LB_MODEL", "claude-sonnet-5-6")
PER_RUN = int(os.environ.get("LB_CHAPTERS", "2"))
MAX_SEARCHES = int(os.environ.get("LB_MAX_SEARCHES", "5"))
TODAY = datetime.date.today().isoformat()

EDITABLE = {"text", "signals", "know", "observing", "questions", "previously", "quote"}
KINDS = {"fact", "interpretation", "hypothesis", "prediction", "observation"}
ALLOWED_TAGS = {"p", "em", "strong", "a"}

PROMPT = """You are the research editor of "The Living Book of Hospitality", published by Enfora Studio: a living book about hospitality (hotels, guests, travel) whose chapters are revised as the world changes. It reads like a 1960s–70s luxury travel catalogue crossed with an essay: calm, precise, never breathless.

Today is {today}. Research chapter {n}, "{title}": {dek}

The chapter currently says (JSON blocks, keep their ids):
{blocks}

Sources already logged (do not return these again):
{seen}

1. Search the web for what has been published in roughly the last 30 days that bears on this chapter. Prefer, in this order: UN Tourism, Eurostat, national statistics and tourism offices, academic studies, reports from recognised consultancies and industry bodies, specialist hospitality press (e.g. Skift, Hospitality Net, Hotel Management), notable hotel openings. Skip opinion pieces, press releases with no substance, listicles, and anything you cannot open.
2. Keep at most 3 items. For each, only state what the source actually says. Copy every figure exactly, with its unit, year and scope. Never invent or estimate numbers, studies, quotes or references. If a page is unclear, leave the figure out.
3. Decide whether the chapter should change. Always refresh "Signals from the world" with the new items. Propose changes to other blocks only if the evidence changes or meaningfully enriches the chapter's understanding: a conclusion, a hypothesis, an open question. One news item alone never rewrites a conclusion. When a belief changes, add or update a "previously" block.

Write in English, in the book's voice. Synthesise into the chapter's argument; do not write dated news items into the prose.

Answer with ONE JSON object and nothing else:
{{
 "evidence": [{{"url": "...", "publisher": "...", "title": "...", "published": "YYYY-MM-DD or null", "summary": "2 sentences in your own words", "claims": [{{"text": "exact claim with figure", "kind": "fact"}}], "relevance": "why it matters for this chapter", "significance": "low|medium|high"}}],
 "signals": [{{"text": "one sentence, our words", "evidence": 0}}],
 "editor_note": null or "Only if the evidence suggests that this topic deserves a chapter of its own, or that the chapter's title no longer fits: one or two sentences in Spanish for the editor. Never otherwise.",
 "proposal": null or {{
   "summary": "one sentence: what changed in the chapter and why",
   "summary_es": "the same in Spanish, for the editor",
   "edits": [{{"op": "replace|insert_after|remove", "id": "block id", "block": {{...full block for replace/insert_after...}}, "why": "...", "evidence": [0]}}]
 }}
}}
Editable block types: text {{"id","type":"text","html":"<p>..</p>"}}, know/observing {{"id","type","items":[{{"text","kind":"fact|interpretation|hypothesis|prediction"}}]}}, questions {{"id","type":"questions","items":["..."]}}, previously {{"id","type":"previously","since":"YYYY-MM-DD","before","now","why"}}, quote {{"id","type":"quote","text","cite","kind"}}. Use new ids for new blocks. Do not touch figures, charts, case studies or images."""


def call(prompt):
    key = os.environ.get("ANTHROPIC_API_KEY")
    body = {
        "model": MODEL, "max_tokens": 8000,
        "tools": [{"type": "web_search_20250305", "name": "web_search", "max_uses": MAX_SEARCHES}],
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(API, data=json.dumps(body).encode(), headers={
        "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        res = json.load(r)
    text = "".join(b.get("text", "") for b in res.get("content", []) if b.get("type") == "text")
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("no JSON in the answer")
    return json.loads(m.group(0))


def clean_html(h):
    h = re.sub(r"<(/?)(\w+)([^>]*)>", lambda m: m.group(0) if m.group(2).lower() in ALLOWED_TAGS and (
        m.group(2).lower() != "a" or m.group(1) or re.fullmatch(r'\s+href="https://[^"\s<>]+"', m.group(3))) else "", h)
    return h if h.strip().startswith("<p>") else "<p>" + h + "</p>"


def valid_block(b):
    if not isinstance(b, dict) or b.get("type") not in EDITABLE or not re.fullmatch(r"[a-z0-9-]{1,40}", str(b.get("id", ""))):
        return None
    b = copy.deepcopy(b)
    if b["type"] == "text":
        b["html"] = clean_html(str(b.get("html", "")))
        b.pop("margin", None)
    if b["type"] in ("know", "observing"):
        b["items"] = [{"text": str(i["text"]), "kind": i.get("kind") if i.get("kind") in KINDS else "interpretation"}
                      for i in b.get("items", []) if isinstance(i, dict) and i.get("text")]
    if b["type"] == "questions":
        b["items"] = [str(q) for q in b.get("items", []) if q]
    return b


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("research: ANTHROPIC_API_KEY is not set; nothing to do")
        return
    book = json.load(open(os.path.join(SRC, "book.json"), encoding="utf-8"))
    src_path = os.path.join(SRC, "sources.json")
    sources = json.load(open(src_path, encoding="utf-8"))
    seen = {e.get("url") for p in glob.glob(os.path.join(SRC, "evidence", "*.json")) for e in [json.load(open(p))]}
    seen |= {s.get("url") for s in sources["sources"]}
    chs = book["chapters"]
    start = datetime.date.today().toordinal() * PER_RUN % len(chs)
    todo = [chs[(start + i) % len(chs)] for i in range(min(PER_RUN, len(chs)))]
    report, notes = [], []
    for c in todo:
        revs = sorted(glob.glob(os.path.join(SRC, "revisions", c["slug"], "*.json")))
        cur = [json.load(open(p, encoding="utf-8")) for p in revs]
        cur = [r for r in cur if r.get("status") == "published"]
        if not cur or cur[-1]["date"] >= TODAY:
            continue
        cur = cur[-1]
        try:
            out = call(PROMPT.format(today=TODAY, n=c["n"], title=c["title"], dek=c["dek"],
                                     blocks=json.dumps(cur["blocks"], ensure_ascii=False)[:30000],
                                     seen="\n".join(sorted(u for u in seen if u)) or "(none)"))
        except Exception as ex:
            print(f"research: {c['slug']}: {ex}")
            continue
        ids = []
        for e in out.get("evidence", [])[:3]:
            url = str(e.get("url", ""))
            if not url.startswith("https://") or url in seen:
                ids.append(None)
                continue
            sid = slug(f'{e.get("publisher", "src")}-{e.get("title", "")}')[:60] or f"src-{len(seen)}"
            rec = {"id": f"{TODAY}-{sid}", "collected": TODAY, "source": sid, "url": url,
                   "published": e.get("published"), "title": e.get("title"), "summary": e.get("summary"),
                   "chapter": c["slug"], "relevance": e.get("relevance"), "significance": e.get("significance", "low"),
                   "claims": e.get("claims", []), "status": "matched", "duplicate_of": None}
            json.dump(rec, open(os.path.join(SRC, "evidence", rec["id"] + ".json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            sources["sources"].append({"id": sid, "publisher": e.get("publisher"), "title": e.get("title"), "url": url,
                                       "type": "web", "status": "cited", "published": e.get("published"), "accessed": TODAY})
            seen.add(url)
            ids.append(sid)
        note = out.get("editor_note")
        if note:
            notes.append((c, str(note)))
        if not any(ids):
            continue
        # build the new revision
        new = copy.deepcopy(cur)
        for k in ("_path", "_n", "_prev"):
            new.pop(k, None)
        new.update({"date": TODAY, "status": "published", "demo": False, "approved_by": "Enfora Studio",
                    "changes": [], "summary": "New signals from the world."})
        sig = [{"text": s["text"], "kind": "observation", "source": ids[s["evidence"]]}
               for s in out.get("signals", []) if isinstance(s.get("evidence"), int) and s["evidence"] < len(ids) and ids[s["evidence"]]]
        blocks = new["blocks"]
        sb = next((b for b in blocks if b["type"] == "signals"), None)
        if sig:
            if sb is None or sb.get("demo"):
                old = sb["items"] if sb and not sb.get("demo") else []
                sb_new = {"id": "signals", "type": "signals", "items": (sig + old)[:5]}
                if sb is None:
                    at = next((i for i, b in enumerate(blocks) if b["type"] in ("know", "observing", "questions", "sources")), len(blocks))
                    blocks.insert(at, sb_new)
                else:
                    blocks[blocks.index(sb)] = sb_new
            else:
                sb["items"] = (sig + sb["items"])[:5]
            new["changes"].append({"block": "signals", "kind": "revised", "why": "New evidence logged by the research engine.",
                                   "sources": [i for i in ids if i]})
        prop = out.get("proposal") or {}
        for ed in prop.get("edits", []) or []:
            op, bid = ed.get("op"), ed.get("id")
            idx = next((i for i, b in enumerate(blocks) if b["id"] == bid), None)
            if idx is not None and blocks[idx]["type"] not in EDITABLE:
                continue
            ev = [ids[i] for i in ed.get("evidence", []) if isinstance(i, int) and i < len(ids) and ids[i]]
            if op == "remove" and idx is not None:
                blocks.pop(idx)
                new["changes"].append({"block": bid, "kind": "removed", "why": ed.get("why", ""), "sources": ev})
                continue
            b = valid_block(ed.get("block"))
            if not b:
                continue
            if op == "replace" and idx is not None:
                blocks[idx] = b
                new["changes"].append({"block": b["id"], "kind": "revised", "why": ed.get("why", ""), "sources": ev})
            elif op == "insert_after" and b["id"] not in {x["id"] for x in blocks}:
                blocks.insert((idx + 1) if idx is not None else len(blocks), b)
                new["changes"].append({"block": b["id"], "kind": "added", "why": ed.get("why", ""), "sources": ev})
        if not new["changes"]:
            continue
        if prop.get("summary"):
            new["summary"] = prop["summary"]
        srcb = next((b for b in blocks if b["type"] == "sources"), None)
        if srcb is None:
            srcb = {"id": "sources", "type": "sources", "ids": []}
            blocks.append(srcb)
        for i in ids:
            if i and i not in srcb["ids"]:
                srcb["ids"].insert(0, i)
        os.makedirs(os.path.join(SRC, "revisions", c["slug"]), exist_ok=True)
        json.dump(new, open(os.path.join(SRC, "revisions", c["slug"], TODAY + ".json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        report.append((c, new, prop.get("summary_es") or "", [x for x in sources["sources"] if x["id"] in ids]))
    json.dump(sources, open(src_path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    if notes and not report:
        # nothing to revise, but a suggestion about the contents is still worth a pull request
        open(os.path.join(SRC, "evidence", f"{TODAY}-editor-note.json"), "w", encoding="utf-8").write(
            json.dumps({"date": TODAY, "notes": [{"chapter": c["slug"], "note": n} for c, n in notes]}, indent=2, ensure_ascii=False))
    if report or notes:
        lines = [f"## Propuesta de revisión · {TODAY}", "",
                 "Revisa los cambios y las fuentes. **Fusionar este PR publica la revisión**; cerrarlo la descarta.", ""]
        for c, new, es, srcs in report:
            lines += [f"### {c['n']} · {c['title']}", "", es or new["summary"], ""]
            for ch in new["changes"]:
                lines.append(f"- **{ch['kind']}** `{ch['block']}`: {ch['why']}")
            lines += ["", "Fuentes nuevas:"] + [f"- [{s['publisher']}: {s['title']}]({s['url']})" for s in srcs] + [""]
        if notes:
            lines += ["### Sugerencias para el índice", "",
                      "El motor no cambia títulos ni capítulos: solo te lo sugiere. Si estás de acuerdo, se hace a mano (ver docs/living-book.md).", ""]
            lines += [f"- **{c['n']} · {c['title']}**: {n}" for c, n in notes] + [""]
        open(os.path.join(ROOT, "pr-body.md"), "w", encoding="utf-8").write("\n".join(lines))
    print(f"research: {len(report)} chapter revision(s) proposed")


if __name__ == "__main__":
    sys.exit(main())
