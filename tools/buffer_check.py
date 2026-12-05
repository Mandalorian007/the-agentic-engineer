#!/usr/bin/env python3
"""
Check the content buffer.

One `/create-content` fills one Monday: a post and its surface kit. So the
buffer is a ledger of upcoming Mondays, each one shipped or empty.

Usage:
    uv run tools/buffer_check.py                   # print the report
"""

import sys
import argparse
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Optional
import yaml

# Add parent directory to path to import lib modules
sys.path.insert(0, str(Path(__file__).parent.parent))
from lib.config import (
    load_config,
    get_publishing_config,
    get_publishing_rate,
    get_stream_config,
)
from lib.scheduling import get_next_publish_date, format_schedule_label
from lib.surface import missing_files

# How far ahead the ledger looks.
LOOKAHEAD_MONTHS = 2

project_root = Path(__file__).parent.parent


def extract_field_from_mdx(mdx_file: Path, field: str) -> Optional[str]:
    """Read one frontmatter field, or None if the file has no usable frontmatter."""
    try:
        content = mdx_file.read_text(encoding='utf-8')
        if not content.startswith('---'):
            return None
        parts = content.split('---', 2)
        if len(parts) < 3:
            return None
        return yaml.safe_load(parts[1]).get(field)
    except Exception:
        return None


def get_scheduled(content_dir: Path, label_field: str) -> List[Dict]:
    """Every entry with a future publish date, labelled by the given field."""
    scheduled = []
    now = datetime.now(timezone.utc)

    for mdx_file in content_dir.glob("*.mdx"):
        date_str = mdx_file.name[:10]
        try:
            entry_date = datetime.strptime(date_str, "%Y-%m-%d").replace(
                hour=11, tzinfo=timezone.utc
            )
        except ValueError:
            continue
        if entry_date > now:
            label = (extract_field_from_mdx(mdx_file, label_field)
                     or extract_field_from_mdx(mdx_file, 'title')
                     or mdx_file.name)
            scheduled.append({
                "filename": mdx_file.name,
                "path": mdx_file,
                "label": label,
                "date": entry_date,
                "date_str": date_str,
                "shape": extract_field_from_mdx(mdx_file, 'shape'),
            })

    scheduled.sort(key=lambda x: x["date"])
    return scheduled


def get_upcoming_slots(pub_config: Dict, count: int,
                       now: datetime = None) -> List[datetime]:
    """The next N publish days from the schedule."""
    if now is None:
        now = datetime.now(timezone.utc)
    slots = []
    cursor = now.replace(tzinfo=None)
    for _ in range(count):
        cursor = get_next_publish_date(cursor, pub_config)
        slots.append(cursor.replace(tzinfo=timezone.utc))
    return slots


def build_ledger(slots: List[datetime], posts: List[Dict]) -> List[Dict]:
    """One row per upcoming publish day: shipped (has a post) or empty."""
    ledger = []
    for slot in slots:
        slot_str = slot.strftime("%Y-%m-%d")
        post = next((p for p in posts if p["date_str"] == slot_str), None)
        ledger.append({
            "date": slot, "date_str": slot_str,
            "post": post, "state": "shipped" if post else "empty",
        })
    return ledger


def find_off_cadence(slots: List[datetime], posts: List[Dict]) -> List[Dict]:
    """
    Scheduled files that do not land on any upcoming publish day.

    Without this, an entry moved to a Tuesday silently disappears from the
    report and looks like missing content.
    """
    slot_strs = {s.strftime("%Y-%m-%d") for s in slots}
    horizon = max(slots).strftime("%Y-%m-%d") if slots else ""
    off = [
        {**item, "kind": "post"}
        for item in posts
        if item["date_str"] not in slot_strs and item["date_str"] <= horizon
    ]
    return sorted(off, key=lambda i: i["date_str"])


# Status is rated on how many upcoming Mondays are fully shipped before the
# first one that isn't. Counting slots keeps the rating readable straight off
# the ledger and keeps its meaning if the cadence changes.
LOW_MAX_RUN = 0      # the very next Monday needs a /create-content
WARN_MAX_RUN = 2     # a gap inside the next two or three


def rate(ledger: List[Dict]) -> Dict:
    run = 0
    for row in ledger:
        if row["state"] != "shipped":
            break
        run += 1
    if run <= LOW_MAX_RUN:
        status, color = "🚨 LOW", 0xE74C3C
    elif run <= WARN_MAX_RUN:
        status, color = "⚠️ WARN", 0xF1C40F
    else:
        status, color = "✅ GOOD", 0x2ECC71
    next_gap = next((r["date"] for r in ledger if r["state"] != "shipped"), None)
    return {
        "status": status,
        "color": color,
        "shipped": sum(1 for r in ledger if r["state"] == "shipped"),
        "total": len(ledger),
        "next_gap": next_gap,
    }


def kit_status(post: Optional[Dict]) -> str:
    """Empty when the post's surface kit is complete, else what is missing."""
    if not post:
        return ""
    missing = missing_files(post["path"].stem, post.get("shape"))
    return f"   ⚠️ kit missing {', '.join(missing)}" if missing else ""


def format_row(row: Dict) -> str:
    """`Mon Sep 14   Post title`, or a dash for an empty slot."""
    day = row["date"].strftime("%a %b %d")
    if row["state"] == "empty":
        return f"{day}   —"
    return f"{day}   {row['post']['label']}{kit_status(row['post'])}"


def main():
    parser = argparse.ArgumentParser(description="Check the content buffer")
    parser.parse_args()

    try:
        config = load_config()
    except Exception as e:
        print(f"❌ Error loading configuration: {e}", file=sys.stderr)
        sys.exit(1)

    posts_dir = project_root / get_stream_config(config, "posts")["content_dir"]
    if not posts_dir.exists():
        print(f"❌ Error: Content directory not found: {posts_dir}", file=sys.stderr)
        sys.exit(1)
    posts = get_scheduled(posts_dir, "title")

    pub_config = get_publishing_config(config, "posts")
    schedule_label = format_schedule_label(pub_config)
    rate_info = get_publishing_rate(config, "posts")
    slot_count = max(2, round(LOOKAHEAD_MONTHS * rate_info["posts_per_month"]))
    slots = get_upcoming_slots(pub_config, count=slot_count)
    ledger = build_ledger(slots, posts)
    off_cadence = find_off_cadence(slots, posts)
    rating = rate(ledger)

    # Terminal report.
    rule = "─" * 54
    print(f"\n{rating['status']} · Content Buffer")
    if rating["next_gap"]:
        days = (rating["next_gap"] - datetime.now(timezone.utc)).days
        print(f"Next /create-content needed for  {rating['next_gap'].strftime('%a %b %d')}  ·  {days} days")
    else:
        print(f"No gaps in the next {rating['total']} Mondays")
    print(schedule_label)
    print(rule)
    print(f"{rating['shipped']} of {rating['total']} Mondays shipped")
    for row in ledger:
        print(f"   {format_row(row)}")
    print()

    if off_cadence:
        print("⚠️ Off-cadence (not on a publish day)")
        for item in off_cadence:
            print(f"   {item['date_str']}   {item['kind']}: {item['label']}")
        print()


if __name__ == "__main__":
    main()
