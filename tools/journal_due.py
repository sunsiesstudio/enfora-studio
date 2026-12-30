#!/usr/bin/env python3
"""Prints build=true when a Journal post has reached its date and is not in the feed yet, build=false otherwise.
Used by the daily run of .github/workflows/admin-build.yml. A missed day is caught up on the next run."""
import datetime, glob, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
today = os.environ.get("BUILD_DATE") or datetime.date.today().isoformat()
feed = open(os.path.join(ROOT, "blog", "feed.xml"), encoding="utf-8").read()
posts = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(ROOT, "blog", "posts", "*.json"))]
due = [p["slug"] for p in posts if not p.get("draft") and not p.get("archived") and p["cat"] != "case" and p["date"] <= today and f'/blog/{p["slug"]}.html</guid>' not in feed]
print("build=" + ("true" if due else "false"))
