---
description: Ledger of upcoming Mondays: shipped, half-shipped, or empty.
---

Run the buffer check to see which upcoming Mondays still need a `/create-content`.

Usage:
- `/check-buffer` — the ledger

Execute:
```
uv run tools/buffer_check.py
```

## How to read it

One `/create-content` fills one Monday: a post and its surface kit. The ledger is one row per Monday for the next two months:

```
Mon Sep 14   Run Claude Code From Your Phone…
Mon Sep 21   Run Claude Code on Any Model…
Mon Sep 28   —
```

| Row | Meaning |
|---|---|
| post | shipped |
| post with `⚠️ kit missing …` | the surface kit is incomplete; run `uv run tools/verify_content.py <stem>` |
| — | empty; needs a `/create-content` |

Status is how many Mondays are fully shipped before the first one that isn't:
0 is 🚨 LOW (next Monday is open), 1-2 is ⚠️ WARN, 3+ is ✅ GOOD. "Next
/create-content needed for" is the first non-shipped Monday.

Anything scheduled that does not fall on a publish day is listed under
off-cadence so a file moved to a Tuesday cannot silently vanish.

## What to do with it

If the next Monday is open: `/create-content <transcript>`. To pull a later post forward into a gap: `uv run tools/move_post_date.py
<from> <to>` (its surface kit moves with it).
