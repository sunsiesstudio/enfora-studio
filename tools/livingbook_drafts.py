#!/usr/bin/env python3
"""Living Book drafts: the bridge between the admin (enforastudio.com/admin) and the immutable revisions.

The admin edits content/livingbook/drafts/<chapter>.json, one draft per chapter. Published revisions are never
touched. When a draft is saved with "publish" ticked, this script turns it into a new revision dated today
(Madrid), records what changed, clears the tick and rebases the draft on the new revision.

It also:
- creates a draft for any chapter that does not have one yet;
- refreshes an untouched draft when a newer revision arrives (e.g. a merged research proposal);
- keeps a chapter's former titles when its title is changed in the admin (book.json → titles).

Run before tools/build_livingbook.py. Standard library only (Pillow optional, for image sizes).
"""
import copy, datetime, glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "content", "livingbook")
DRAFTS = os.path.join(SRC, "drafts")
CONTENT = ("eyebrow", "dek", "blocks")


def today():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("Europe/Madrid")).date()
    except Exception:
        return datetime.date.today()


def jload(p):
    return json.load(open(p, encoding="utf-8"))


def jsave(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


# ── minimal Markdown <-> HTML for chapter prose (paragraphs, italic, bold, links) ──

def md_to_html(md):
    out = []
    for para in re.split(r"\n\s*\n", (md or "").strip()):
        if not para.strip():
            continue
        t = html.escape(" ".join(l.strip() for l in para.splitlines()), quote=False)
        t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', t)
        t = re.sub(r"\*\*(.+?)\*\*|__(.+?)__", lambda m: f"<strong>{m.group(1) or m.group(2)}</strong>", t)
        t = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?!\*)|(?<![_\w])_(?!\s)(.+?)(?<!\s)_(?![_\w])", lambda m: f"<em>{m.group(1) or m.group(2)}</em>", t)
        out.append(f"<p>{t}</p>")
    return "".join(out)


def html_to_md(h):
    h = h or ""
    h = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', r"[\2](\1)", h, flags=re.S)
    h = re.sub(r"</?(strong|b)>", "**", h)
    h = re.sub(r"</?(em|i)>", "*", h)
    paras = re.findall(r"<p>(.*?)</p>", h, flags=re.S) or [h]
    return "\n\n".join(html.unescape(re.sub(r"<[^>]+>", "", p)).strip() for p in paras)


# ── revision blocks  <->  admin-friendly draft blocks ──

def to_draft(b):
    b = copy.deepcopy(b)
    if b["type"] == "text":
        b["text"] = html_to_md(b.pop("html", ""))
        m = b.pop("margin", None)
        if m:
            b["margin_label"], b["margin_text"] = m.get("label", "Note"), html_to_md(m.get("text", ""))
    elif b["type"] == "questions":
        b["items"] = [{"text": q} for q in b.get("items", [])]
    elif b["type"] == "compare":
        b["rows"] = [{"cells": list(r)} for r in b.get("rows", [])]
    elif b["type"] == "figure":
        b["src"] = "/" + b["src"].lstrip("/")
        b["_src_was"] = b["src"]
    return b


def size_of(src):
    try:
        from PIL import Image
        return Image.open(os.path.join(ROOT, src.lstrip("/"))).size
    except Exception:
        return None


def to_revision(b):
    b = copy.deepcopy(b)
    t = b["type"]
    if t == "text":
        b["html"] = md_to_html(b.pop("text", ""))
        lab, txt = b.pop("margin_label", None), b.pop("margin_text", None)
        if txt:
            b["margin"] = {"label": lab or "Note", "text": md_to_html(txt)[3:-4]}
    elif t == "questions":
        b["items"] = [i["text"] if isinstance(i, dict) else i for i in b.get("items", []) if i]
    elif t == "compare":
        b["rows"] = [r["cells"] if isinstance(r, dict) else r for r in b.get("rows", [])]
    elif t == "figure":
        src = str(b.get("src", "")).lstrip("/")
        b["src"] = src
        if "/" + src != b.get("_src_was") or not b.get("width"):
            # a new photo chosen in the admin: measure it, forget the old small version
            wh = size_of(src)
            if wh:
                b["width"], b["height"] = wh
            b.pop("src_small", None)
        b.setdefault("size", "full")
    for k in [k for k in b if k.startswith("_")]:
        b.pop(k)
    if not b.get("id"):
        b["id"] = f'{t}-{abs(hash(json.dumps(b, sort_keys=True))) % 10**6}'
    return {k: v for k, v in b.items() if v not in (None, "", [])}


def draft_from(rev):
    return {"chapter": rev["chapter"], "based_on": rev["date"], "publish": False,
            "summary": "", "why": "", "eyebrow": rev.get("eyebrow", ""), "dek": rev.get("dek", ""),
            "blocks": [to_draft(b) for b in rev["blocks"]]}


def content_of_draft(d):
    return {"eyebrow": d.get("eyebrow", ""), "dek": d.get("dek", ""), "blocks": [to_revision(b) for b in d.get("blocks", [])]}


def content_of_rev(r):
    return {"eyebrow": r.get("eyebrow", ""), "dek": r.get("dek", ""), "blocks": r["blocks"]}


def same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def revisions(slug):
    out = []
    # <date>-2.json, a second revision on the same day, comes after <date>.json
    for p in sorted(glob.glob(os.path.join(SRC, "revisions", slug, "*.json")), key=lambda p: (len(p), p)):
        r = jload(p)
        if r.get("status") == "published":
            out.append(r)
    out.sort(key=lambda r: r["date"])
    return out


def main():
    book_p = os.path.join(SRC, "book.json")
    book = jload(book_p)
    day = today()
    changed_book = False

    # photos chosen in the admin arrive as "/img/uploads/…": normalise, measure, drop a stale small version
    for im in [book.get("cover")] + [c.get("image") for c in book["chapters"]]:
        if not im or not im.get("src"):
            continue
        src = im["src"].lstrip("/")
        small = (im.get("src_small") or "").lstrip("/")
        stem = src.rsplit(".", 1)[0]
        if src != im["src"] or (small and not small.startswith(stem)) or not im.get("width"):
            im["src"] = src
            if small and not small.startswith(stem):
                im.pop("src_small", None)
            wh = size_of(src)
            if wh:
                im["width"], im["height"] = wh
            changed_book = True
    for c in book["chapters"]:
        if c.get("closed") is not None and not (c["closed"] or {}).get("date"):
            c.pop("closed")
            changed_book = True
        if c.get("titles") == []:
            c.pop("titles")
            changed_book = True

    # former titles: when a title changes in the admin, the old one is kept for the past
    for c in book["chapters"]:
        last = c.get("_title_was")
        if last and last != c["title"]:
            c.setdefault("titles", []).append({"until": (day - datetime.timedelta(days=1)).isoformat(), "title": last})
            print(f"drafts: {c['slug']}: title changed from {last!r}")
        if c.get("_title_was") != c["title"]:
            c["_title_was"] = c["title"]
            changed_book = True
    if changed_book:
        jsave(book_p, book)

    published = 0
    for c in book["chapters"]:
        slug = c["slug"]
        revs = revisions(slug)
        dp = os.path.join(DRAFTS, f"{slug}.json")
        latest = revs[-1] if revs else None
        d = jload(dp) if os.path.exists(dp) else None

        if d is None:
            if latest:
                jsave(dp, draft_from(latest))
            continue

        if d.get("publish"):
            new = content_of_draft(d)
            base = latest or {"blocks": [], "eyebrow": "", "dek": ""}
            if latest and same(new, content_of_rev(latest)):
                print(f"drafts: {slug}: nothing changed, not published")
            else:
                old_ids = {b["id"]: b for b in base["blocks"]}
                new_ids = {b["id"] for b in new["blocks"]}
                why = d.get("why") or "Editorial revision."
                changes = []
                for b in new["blocks"]:
                    if b["id"] not in old_ids:
                        changes.append({"block": b["id"], "kind": "added", "why": why, "sources": []})
                    elif not same(b, old_ids[b["id"]]):
                        changes.append({"block": b["id"], "kind": "revised", "why": why, "sources": []})
                for bid in old_ids:
                    if bid not in new_ids:
                        changes.append({"block": bid, "kind": "removed", "why": why, "sources": []})
                date = day.isoformat()
                name = date
                n = 1
                while os.path.exists(os.path.join(SRC, "revisions", slug, name + ".json")):
                    n += 1
                    name = f"{date}-{n}"
                rev = {"chapter": slug, "date": date, "status": "published", "demo": bool(book.get("demo")),
                       "approved_by": "Enfora Studio", "summary": d.get("summary") or "Editorial revision.",
                       "changes": changes, "eyebrow": new["eyebrow"], "dek": new["dek"], "blocks": new["blocks"]}
                if latest and latest.get("stage") and d.get("keep_stage", True):
                    rev["stage"] = latest["stage"]
                if d.get("finished"):
                    rev.pop("stage", None)
                jsave(os.path.join(SRC, "revisions", slug, name + ".json"), rev)
                print(f"drafts: {slug}: published revision {name}")
                published += 1
                latest = rev
            jsave(dp, draft_from(latest))
            continue

        # an untouched draft follows the newest revision (e.g. after a research proposal is merged)
        if latest and d.get("based_on") != latest["date"]:
            base = next((r for r in revs if r["date"] == d.get("based_on")), None)
            if base is None or same(content_of_draft(d), content_of_rev(base)):
                jsave(dp, draft_from(latest))
                print(f"drafts: {slug}: draft refreshed from {latest['date']}")
            else:
                print(f"drafts: {slug}: draft has unpublished edits based on {d.get('based_on')}; newer revision {latest['date']} exists")

    print(f"drafts: {published} revision(s) published")


if __name__ == "__main__":
    sys.exit(main())
