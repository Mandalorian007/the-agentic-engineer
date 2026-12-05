# The Agentic Engineer

Source for [agentic-engineer.com](https://agentic-engineer.com). The blog, and the
agent pipeline that writes, lints, and ships it.

## What you're looking at

If you got here from the site: this repo is the argument. The posts about encoding
your own workflow into agents were themselves produced by an encoded workflow, and
it's all here.

Worth reading first:

| Where | What's in it |
|---|---|
| [`.claude/`](.claude/) | The `/create-content` command, the subagents it drives, and the `my-voice` skill. This is the encoded workflow. |
| [`tools/`](tools/) | Scheduling, SEO checks, social validation, image conversion. |
| [`lib/`](lib/) | Frontmatter parsing, publish-date math, post validators. |
| [`.vale.ini`](.vale.ini) | Prose linting. Posts fail if the writing is sloppy. |
| [`.github/workflows/`](.github/workflows/) | Scheduled social posting and content-buffer checks. |
| [`website/content/posts/`](website/content/posts/) | Every post, as source. |
| [`newsletter/`](newsletter/) | The newsletter's copy, and notes on the Buttondown API. |

`.claude/` is the interesting part. One command, `/create-content`, encodes
the whole path from a spoken transcript to a Monday: the cleaned transcript,
the post, the newsletter issue derived from it, the surface kit for the part
a person does by hand, a verify table proving every piece landed, and the
commit. It does the work through seven subagents in `.claude/agents/`
(four writers, three quality-control agents that fix in place), all of which
load one skill, `my-voice`, so the voice is defined once. Nothing in this
repo is written by hand from a blank file.

## The weekly routine

If you are coming back to this repo after a while, this is all you need.

| When | What | Command |
|---|---|---|
| Any day | Turn a transcript into next Monday's post, issue, and surface kit | `/create-content <transcript>` |
| Publish morning (Monday) | Put the post in front of people, by hand | Open Discord, copy the surface kit: LinkedIn text post; Hacker News (claim posts) or Reddit (tutorials). Answer replies. |
| Saturday | Discord tells you which Mondays are empty | `/check-buffer` any time to see it yourself |
| Monthly | Real readers, not crawlers | `/traffic` |

`/create-content` does everything except the Monday paste: next open Monday,
the cleaned transcript, the post, the newsletter issue derived from it, the
surface kit (tweet, LinkedIn, and Hacker News or Reddit copy), quality
control, a verify table, commit, push. Nothing goes live at push; Vercel, the
issue sender, and the tweet all fire on the post's date. Pass `--no-push` to
stop before the push.

The cadence is weekly, Mondays, set in `blog-config.yaml`. To pull a post
into an earlier gap: `uv run tools/move_post_date.py <from> <to>` (its surface
kit moves with it), again with `--stream newsletter` for its issue.

What changed on 2026-09-21, in case you remember the old shape: `/ship` and
the five commands it chained became `/create-content` plus subagents; the
input is a transcript rather than an idea; social copy moved out of post
frontmatter into `surface/<stem>/` files; `tools/verify_content.py` gates the
commit; the voice rules live in `.claude/skills/my-voice/`. Before that, on
2026-09-12, the two pipelines became `/ship`, issues became derived from
posts, and the cadence went weekly.

## Features

- ✅ **Next.js 16**: Modern static site generation with App Router
- ✅ **MDX Content**: Write in MDX with frontmatter, deploy with git push
- ✅ **AI Content Generation**: Complete blog posts with AI-generated images via the `aitk` CLI
- ✅ **Social Media Automation**: Auto-generate and post to Twitter/LinkedIn via GitHub Actions
- ✅ **Quality Checks**: SEO analysis + Vale prose linting + Social validation
- ✅ **Scheduled Publishing**: Configure publish cadence (weekly/monthly), posts auto-appear on schedule
- ✅ **Content Buffer Monitoring**: Discord notifications for content pipeline status
- ✅ **Category System**: 7 hardcoded categories for consistent organization
- ✅ **Theme Toggle**: Light/dark mode with next-themes
- ✅ **Vercel Deploy**: Automatic deployment on git push

## Quick Start

### 1. Setup (One-time)

**Requirements:**
- Node.js 18+ and pnpm
- Python 3.10+ (for content generation tools)
- [`aitk`](#ai-toolkit-aitk) CLI installed and configured (`aitk config`) — used for image generation
- Vale (optional, for prose linting): `brew install vale`

**Configuration:**

1. **Install dependencies:**
   ```bash
   # Python tools
   uv sync

   # Next.js site
   cd website && pnpm install
   ```

2. **Configure environment:**
   ```bash
   # Image generation credentials (one-time, interactive)
   aitk config

   # Secrets come from Infisical (project linked in .infisical.yaml), not a
   # .env.local file. Log in once, then run tools through tools/with-secrets:
   infisical login
   tools/with-secrets uv run tools/send_issue.py --dry-run
   ```

3. **Verify setup:**
   ```bash
   uv run tools/setup_check.py
   ```
   This validates your entire setup and provides actionable feedback.

4. **Start development server:**
   ```bash
   cd website && pnpm dev
   ```
   Visit http://localhost:3000

### 2. Create content

```bash
/create-content path/to/transcript.txt
/create-content path/to/transcript.txt --date 2026-10-05 --no-push
```

One command, one Monday. Record yourself talking through the idea, hand it
the transcript, and it runs, in order:

1. Next open Monday from the schedule
2. The cleaned transcript, `transcripts/<stem>.md`: filler out, technical terms resolved, your voice and order kept. This is the only step that may ask you something, and only if the transcript holds something that should not be public (a name, an email, an internal system)
3. The post, by the `blog-writer` agent: MDX with a `shape` (tutorial or claim) and an `aitk` hero image
4. In parallel: the newsletter issue (`newsletter-writer`), the tweet (`x-writer`), and the LinkedIn post plus the Hacker News or Reddit copy (`linkedin-writer`), all into `surface/<stem>/`
5. In parallel: `post-qc`, `issue-qc`, `social-qc`, which run the checks, fix what they find, and re-check
6. `uv run tools/verify_content.py <stem>`: every check, one row each, and a `RE-RUN:` line naming any writer that has to go again
7. Commit on `main` and push, only when the table is clean

Nothing goes live at push. Vercel publishes the post at its frontmatter date, `send-issue.yml` sends the issue that morning, and `post-to-twitter.yml` tweets `x.md` and drops the surface kit into Discord so the manual part is a copy-paste from a phone.

If `aitk` fails to make the image, the run stops and tells you exactly what failed; say "fixed" and it continues. Any single writer can be re-spawned on its own by name against a transcript to redo one artifact.

## Workflow

### Publish morning

The pipeline does everything except the part that only works when a person does it: putting the post in front of people. On publish morning the surface kit is in Discord. Post it on LinkedIn as text (link in the first comment). If it's a claim post, submit it to Hacker News and leave the author comment. If it's a tutorial, post it to r/ClaudeAI as a text post. Answer replies. That's the job.

### Available Commands

- `/create-content <transcript> [--date YYYY-MM-DD] [--no-push]` - Transcript to pushed commit: post, issue, surface kit, verify table
- `/check-buffer` - Slot ledger showing which publish dates are still open, and whether each kit is complete
- `/traffic` - Human-filtered traffic report (Vercel, Search Console, Buttondown), interpreted
- `/setup` - Verify the local environment

### Agents

`/create-content` drives these; each can also be spawned by name to redo one artifact from a transcript:

| Agent | Writes | Fixes |
|---|---|---|
| `blog-writer` | `website/content/posts/<stem>.mdx`, hero image | |
| `newsletter-writer` | `website/content/issues/<stem>.mdx` | |
| `x-writer` | `surface/<stem>/x.md` | |
| `linkedin-writer` | `surface/<stem>/linkedin.md`, `hn.md` or `reddit.md` | |
| `post-qc` | | the post, in place |
| `issue-qc` | | the issue, in place |
| `social-qc` | | the surface kit, in place |

Every agent loads `.claude/skills/my-voice/SKILL.md` (byline, anchors, hard rules, per-surface notes) and the humanizer skill. The voice is defined in that one file.

### Verify

```bash
uv run tools/verify_content.py 2026-10-05-my-post            # every check
uv run tools/verify_content.py 2026-10-05-my-post --only surface
```

One row per check across transcript, post, issue, surface kit, and cross-checks. Rows never disappear; a missing prerequisite reads as `skip` with the reason. Exit 1 if any row failed. The `RE-RUN:` line names the owner of each failure.

### Scheduling Posts

Posts with future dates are automatically hidden until that date:

```yaml
---
title: "My Future Post"
description: "This post won't appear until the date arrives"
date: "2025-12-25T10:00:00Z"  # Future date
category: "tutorials"
hashtags: ["next.js", "automation"]
---
```

Next.js ISR (Incremental Static Regeneration) rebuilds pages hourly, so posts appear within ~1 hour of their scheduled time.

## Post Format

### File Structure

```
website/
├── content/posts/
│   └── 2025-10-12-my-post.mdx          # Single MDX file
└── public/blog/2025-10-12-my-post/
    ├── hero-automation.webp            # Images in WebP
    └── diagram-architecture.webp
```

### Frontmatter Schema

```yaml
---
title: "Post Title"                              # Required, 30-60 chars optimal
description: "SEO description for meta tags"     # Required, 150-160 chars
date: "2025-10-12T10:00:00Z"                    # Required, ISO 8601 with quotes
category: "tutorials"                            # Required, one of 7 categories
hashtags: ["python", "automation", "ai"]         # Optional, freeform display-only
shape: "tutorial"                                # tutorial (surfaces on Reddit) or claim (Hacker News)
---
```

Social copy is not in the frontmatter. It lives in `surface/<stem>/` (see [`surface/README.md`](surface/README.md)).

### Categories (Required)

Every post must have ONE category:

- **tutorials** - Step-by-step how-to guides
- **case-studies** - Real-world project showcases
- **guides** - Beginner-friendly fundamentals
- **lists** - Tips, tools, strategies
- **comparisons** - Product/approach comparisons
- **problem-solution** - Addressing pain points
- **opinions** - Perspectives, myth-busting

### Image References

Use relative paths from MDX file location in MDX:

```markdown
![Alt text describing image](../../public/blog/2025-10-12-my-post/hero-automation.webp)
```

The relative path goes from `website/content/posts/` to `website/public/blog/`. Next.js automatically converts these to `/blog/...` URLs at render time, and IDE markdown preview can resolve the images locally.

## Configuration

### blog-config.yaml

```yaml
blog_name: "The Agentic Engineer"
domain: "agentic-engineer.com"

website_dir: "website"
content_dir: "website/content/posts"
public_images_dir: "website/public/blog"

image_generation:
  default_size: "1024x1024"
  format: "webp"
  quality: 85

publishing:
  frequency: "biweekly"
  day: "monday"              # Publish on Mondays
  anchor: "2026-09-07"       # any date already on the cadence
  time: "11:00:00"           # Publish time (UTC) - 6am EST

categories:
  - tutorials
  - case-studies
  - guides
  - lists
  - comparisons
  - problem-solution
  - opinions
```

### Secrets (Infisical, formerly `.env.local`)

Local secrets live in Infisical: environment `dev`, folder `/` for the Python
tools and `/website` for the site. `tools/with-secrets <command>` injects the
root set (`infisical run --env dev -- <command>`), and `pnpm dev` in `website/`
injects the `/website` set (`pnpm dev:raw` skips Infisical). A `.env.local`
still works if one exists; these are the variable names:

```bash
# Optional: only needed for tools/generate_embedding.py
# (image generation now uses aitk config, not .env.local)
OPENAI_API_KEY=your-key-here

# Optional: Discord webhook for low content buffer notifications
LOW_CONTENT_WEBHOOK=https://discord.com/api/webhooks/...

# Newsletter. These are two different Buttondown keys and they are not
# interchangeable — see newsletter/buttondown-api.md.
#   Account key: subscribers and emails. Also set in website/.env.local,
#   Vercel, and GitHub Actions.
BUTTONDOWN_API_KEY=...
#   Newsletter key: newsletter settings. Found in the `api_key` field of
#   GET /v1/newsletters. Local tooling only. Do not deploy it anywhere.
BUTTONDOWN_NEWSLETTER_KEY=...

# Optional: Search Console feed for tools/traffic_report.py. Locally it uses
# your gcloud login (docs/traffic-report.md); these are only for CI.
# GSC_SERVICE_ACCOUNT_JSON=...
```

## Quality Checks

### SEO Analysis

```bash
uv run tools/seo_check.py website/content/posts/2025-10-12-my-post.mdx
```

**Checks:**
- ✅ Title length (30-60 chars)
- ✅ Description (150-160 chars, required)
- ✅ Category validation (one of 7 options)
- ✅ Heading structure (single H1, proper hierarchy)
- ✅ Content length (300+ words)
- ✅ Image alt text
- ✅ Internal/external links

### Prose Linting with Vale

Vale checks writing style and readability:

```bash
# Install
brew install vale
vale sync

# Lint a post
vale website/content/posts/2025-10-12-my-post.mdx
```

Vale configuration in `.vale.ini`:
- **write-good** rules for clear writing
- **SEO** custom rules
- Ignores code blocks and frontmatter

## Image Generation

Image generation is handled by the [`aitk`](#ai-toolkit-aitk) CLI (OpenAI GPT Image backend, writes WebP directly):

```bash
aitk image generate '<detailed prompt>' \
  -o website/public/blog/YYYY-MM-DD-slug/image.webp \
  -s 1536x1024 -q high -f webp
```

**Example:**
```bash
aitk image generate \
  'modern minimalist illustration of AI automation, blue and purple gradient, clean tech aesthetic, isometric view' \
  -o website/public/blog/2025-10-12-my-post/hero.webp \
  -s 1536x1024 -q high -f webp
```

**Flag notes:**
- Use **single quotes** around the prompt (per `aitk image generate --help`)
- `-s` accepts `1024x1024`, `1536x1024` (landscape, recommended for heroes), or `1024x1536`
- `-q` accepts `low`, `medium`, `high`
- `-f` accepts `png`, `jpeg`, `webp`

**Prompt Tips:**
- Specify style (minimalist, modern, flat design)
- Include colors (blue gradient, warm tones)
- Add perspective (isometric, top-down)
- Describe mood (professional, energetic)

## Voice

Two skills in `.claude/skills/` define how everything here sounds, and every writer and quality-control agent loads both before touching a file:

- **`my-voice`** is this blog's voice: the byline, the lived-experience anchors table, the hard rules (first-person practitioner, no tenure claims, no consulting language, no em dashes, hyphenated technical modifiers, product names verbatim, banned openers and vocabulary), the canonical cadence sample, and per-surface notes for posts, issues, X, LinkedIn, Hacker News, and Reddit. It is the single place the voice is defined; change it there and every agent follows.
- **`humanizer`** is the vendored [`blader/humanizer`](https://github.com/blader/humanizer) skill. It catches the generic AI tells (significance inflation, copula avoidance, AI vocabulary, false ranges, rule-of-three filler). `my-voice` overrides it where they disagree, most visibly on em dashes, which are old voice for this site.

There is no separate humanizer pass. The patterns are applied while drafting, and `tools/verify_content.py` enforces the mechanical parts (dashes, tenure claims, consulting language) as rows.

To humanize a post by hand, load both skills and edit against the canonical sample, `website/content/posts/2026-01-19-ai-toolkit-escape-ecosystem-lock-in.mdx`.

## AI Toolkit (aitk)

This project uses [`aitk`](https://github.com/clipisode/aitk) (AI Toolkit CLI) as the unified surface for AI-backed utilities.

**One-time setup:**
```bash
aitk config           # interactive credential setup (OpenAI, ElevenLabs, etc.)
aitk --help           # list all subcommands
```

**Common needs in this project:**

| Need | Command |
|---|---|
| Generate a hero/diagram image for a blog post | `aitk image generate '<prompt>' -o <path>.webp -s 1536x1024 -q high -f webp` |
| Edit an existing image with a text prompt | `aitk image edit <input> '<prompt>'` |
| Web search (ad-hoc research) | `aitk search '<query>'` |
| Scrape a page for content research | `aitk scrape page <url>` |
| Generate narration/voiceover audio | `aitk audio ...` |
| Generate short video clips | `aitk video ...` |

**Where this matters in the pipeline:**
- The `blog-writer` agent calls `aitk image generate` for the hero image. If it fails, `/create-content` stops and reports the command and error verbatim
- Interactive research can use `aitk search` / `aitk scrape` from the shell, or the existing MCP servers from inside Claude Code

Run `aitk <subcommand> --help` for full flag details on any command.

## Publishing Schedule

The publishing schedule is configurable in `blog-config.yaml`:

```yaml
# Weekly (every Monday) - what this site uses
publishing:
  frequency: "weekly"
  days: ["monday"]
  time: "11:00:00"       # Publish time (UTC) - 6am EST

# Biweekly (every other Monday)
publishing:
  frequency: "biweekly"
  day: "monday"
  anchor: "2026-09-07"   # any date already on the cadence
  time: "11:00:00"

# Monthly (1st and 3rd Monday of each month)
publishing:
  frequency: "monthly"
  day: "monday"
  weeks_of_month: [1, 3]
  time: "11:00:00"
```

`biweekly` and `monthly` are not interchangeable. A `weeks_of_month: [1, 3]`
schedule skips a week whenever a month's 3rd Monday falls early, so one or two
gaps a year stretch to 21 days and the year yields 24 slots. `biweekly` strides
a fixed 14 days from `anchor`, ignoring month boundaries, for 26 slots a year.
Shift the anchor by any multiple of 14 days and nothing changes.

Get the next available publish date:

```bash
uv run tools/next_publish_date.py
```

Output:
```
Next available publish date (2nd Monday of each month):
----------------------------------------
Directory name: 2026-04-13-your-slug-here
Frontmatter date: 2026-04-13T11:00:00Z
Day: Monday, April 13, 2026
```

**Changing frequency:** Just edit `blog-config.yaml` to change the publishing cadence. The entire content pipeline (date calculation, buffer monitoring) automatically adapts.

### Moving Posts to New Dates

Need to reschedule a post? Use the move tool:

```bash
# Preview what will change (dry run)
uv run tools/move_post_date.py 2025-10-27 2025-10-23 --dry-run

# Actually move the post
uv run tools/move_post_date.py 2025-10-27 2025-10-23
```

**What it does:**
- ✅ Renames MDX file with new date
- ✅ Updates frontmatter `date` field
- ✅ Renames image directory
- ✅ Updates all image references in content

**Use cases:**
- Adjusting to a new publishing schedule (e.g., weekly → biweekly)
- Filling gaps in the content calendar
- Moving posts earlier/later based on priorities

## Traffic Report

The Vercel dashboard is not the source of truth for this site: roughly three
quarters of what it counts is datacenter crawler traffic with no referrer.
`tools/traffic_report.py` separates readers from crawlers and lays three feeds
side by side, and `/traffic` runs it and interprets the result.

```bash
uv run tools/traffic_report.py              # last 28 days vs the prior 28
uv run tools/traffic_report.py --days 90
uv run tools/traffic_report.py --since 2025-10-13
uv run tools/traffic_report.py --json
```

- **Vercel Web Analytics** through the logged-in `vercel` CLI (no token needed
  locally). Visitors by day, page, referrer, country, device.
- **Google Search Console** (optional): real search clicks and the queries.
  Needs a service account; see [`docs/traffic-report.md`](docs/traffic-report.md).
- **Buttondown**: subscriber count and new subscribers in the window.

A visitor counts as human if they arrived with a referrer or came direct from
a trusted country (`analytics.trusted_countries` in `blog-config.yaml`). The
report also flags burst days and a low mobile share, which is how a bot fleet
spoofing a search referrer shows up. Full notes in `docs/traffic-report.md`.

## Social Media Automation

The publish-day workflow (`.github/workflows/post-to-twitter.yml`) does two things when a post goes live: tweets it, and drops the post's surface kit into Discord. The tweet is automated because a tweet from a small account is worth exactly what automation costs. LinkedIn, Hacker News, and Reddit are not automated on purpose: they distribute posts from people who show up in the thread, and automating them gets accounts banned.

### How It Works

1. **`/create-content` writes the surface kit** into `surface/<stem>/`: `x.md` for the tweet, `linkedin.md`, and `hn.md` or `reddit.md`
2. **Posts go live daily at 6am EST** (11am UTC) via ISR
3. **GitHub Actions runs at 6:30am EST** (11:30am UTC): `post_to_twitter.py` tweets, then `notify_surface.py` posts the surface kit to the Discord channel (`LOW_CONTENT_WEBHOOK`)
4. **You post the kit** on LinkedIn, and on HN or Reddit depending on the post's shape

This standardized daily schedule means you can publish on ANY day of the week - just schedule a post for that date!

### Setup

1. **X developer App** — at [console.x.com](https://console.x.com), create an App inside a Project with **Read and Write** permission. OAuth 1.0a User Context is the auth flow used; tweepy 4.16+ handles it.

2. **Fund Pay-Per-Use** — the X Free tier was deprecated Feb 6, 2026. The App's account needs a positive credit balance to post.
   - **Billing → Spending controls** → set a spending limit ($5/month is ~12× this pipeline's real usage).
   - **Auto-recharge** is recommended (trigger ~$2, refill $10) so the bot doesn't silently stall when credits run out.
   - **Cost per tweet:** $0.20 (every tweet contains a URL, which puts it in the URL-rate bucket). At weekly cadence that's ~$0.80/month.

3. **Add Twitter credentials as GitHub secrets:**
   - Go to Settings → Secrets and variables → Actions
   - Add these secrets:
     - `TWITTER_API_KEY`
     - `TWITTER_API_KEY_SECRET`
     - `TWITTER_ACCESS_TOKEN`
     - `TWITTER_ACCESS_TOKEN_SECRET`

4. **GitHub Actions workflows:**
   - `.github/workflows/post-to-twitter.yml` - Runs daily at 6:30am EST (11:30am UTC)
   - Posts go live at 6am EST (11am UTC), tweets sent 30 minutes later
   - Manually trigger via GitHub UI for testing

### Platform Requirements

**Twitter:**
- Max 250 chars (reserves 30 for URL)
- Casual, engaging tone
- Emojis encouraged

**LinkedIn (Future):**
- Max 2970 chars (reserves 30 for URL)
- Professional tone
- Longer, detailed posts

### Manual Testing

```bash
# Test Twitter posting locally (--dry-run needs no credentials)
uv run tools/post_to_twitter.py --dry-run

# Preview the surface kit Discord message for a date
uv run tools/notify_surface.py --dry-run --date 2026-10-12
```

## Content Buffer Monitoring

A Discord message every Saturday showing which upcoming Mondays still need a `/create-content`.

### Setup

1. **Add the Discord webhook to Infisical (`dev`, folder `/`), or to `.env.local`:**
   ```bash
   LOW_CONTENT_WEBHOOK=https://discord.com/api/webhooks/YOUR_WEBHOOK_HERE
   ```

2. **Add as GitHub secret:** Settings → Secrets and variables → Actions → `LOW_CONTENT_WEBHOOK`

3. **GitHub Action runs every Saturday at 12:00 UTC** and posts the ledger. The same webhook receives the surface kit on publish mornings.

### Manual Testing

```bash
# Print the ledger. Never posts to Discord, even with a webhook configured.
uv run tools/buffer_check.py

# Actually post it. Only the Saturday workflow normally does this.
uv run tools/buffer_check.py --notify
```

### What it shows

One `/create-content` fills one Monday: a post, the issue derived from it, and the surface kit. The report is one row per Monday for the next two months, with `⚠️ kit missing …` on any post whose kit is incomplete:

```
🚨 LOW · Content Buffer
Next /create-content needed for  Mon Sep 28  ·  16 days
Monday
──────────────────────────────────────────────────────
2 of 9 Mondays shipped
   Mon Sep 14   Run Claude Code From Your Phone…   ✉ The agents run, I go buy shrimp
   Mon Sep 21   Run Claude Code on Any Model…      ✉ …
   Mon Sep 28   —
```

- Status is how many Mondays are fully shipped before the first one that isn't: 0 = 🚨 LOW, 1-2 = ⚠️ WARN, 3+ = ✅ GOOD
- A Monday with a post but no issue (or the reverse) is half-shipped, and the report names the command that fixes it
- Anything scheduled off a publish day is listed separately so it cannot silently vanish

## Local Development

### Start Dev Server

```bash
cd website && pnpm dev
```

Visit http://localhost:3000 for live preview with hot-reload.

### Build for Production

```bash
cd website && pnpm run build
```

Validates TypeScript, MDX, and generates static pages.

## Python Tools (Advanced)

Direct tool usage without Claude Code commands:

**Content Generation:**
- `aitk image generate '<prompt>' -o <path> -f webp` - Generate AI images (see [AI Toolkit (aitk)](#ai-toolkit-aitk))
- `uv run tools/convert_to_webp.py <input> <output>` - Convert existing PNG/JPG to WebP (rarely needed; aitk writes WebP directly)

**Validation:**
- `uv run tools/seo_check.py <mdx-file>` - SEO analysis
- `vale <mdx-file>` - Prose linting

**Utilities:**
- `uv run tools/next_publish_date.py` - Get next available publish date
- `uv run tools/move_post_date.py <old-date> <new-date>` - Move a post to a new date (with `--dry-run` to preview)

## Architecture

### Tech Stack

- **Frontend**: Next.js 16 (App Router) + Tailwind CSS
- **Content**: MDX files with gray-matter frontmatter
- **Styling**: shadcn/ui + @tailwindcss/typography
- **Deployment**: Vercel (auto-deploy on push)
- **Images**: next/image + Vercel CDN
- **Code**: react-syntax-highlighter (oneLight/oneDark themes)

### Code Syntax Highlighting

Code blocks use `react-syntax-highlighter` with PrismLight for optimized bundle size. Only the languages actually used in blog posts are registered.

**Currently registered languages:**
- `bash` / `shell`
- `python`
- `markdown`
- `typescript`
- `javascript`
- `json`
- `yaml`
- `tsx`

**Adding a new language:** If you write a post using a language not listed above (e.g., `go`, `rust`, `sql`), the code will render as plain text without highlighting. To add support:

1. Edit `website/components/code-block.tsx`
2. Add the import: `import go from "react-syntax-highlighter/dist/esm/languages/prism/go";`
3. Register it: `SyntaxHighlighter.registerLanguage("go", go);`
4. Update this list in the README

Available languages: [Prism supported languages](https://github.com/react-syntax-highlighter/react-syntax-highlighter/blob/master/AVAILABLE_LANGUAGES_PRISM.MD)

### Project Structure

```
the-agentic-engineer/
├── .claude/                      # Claude Code commands and hooks
├── lib/                          # Python modules (config, validation, frontmatter)
├── tools/                        # Python CLI tools
├── specs/                        # Architecture docs
└── website/                      # Next.js app (deployed to Vercel)
    ├── app/                      # Routes and layouts
    ├── components/               # React components (shadcn/ui)
    ├── content/posts/            # MDX blog posts
    ├── public/blog/              # Post images (WebP)
    └── lib/                      # TypeScript utilities
```

## Known Gaps (High Leverage)

### Headshot for `/about`

The About page (`website/app/about/page.tsx`) currently renders an initials placeholder (`"MF"`) in the hero. Drop a real headshot at `website/public/about/matthew-fontana.webp` and replace the placeholder `<div>` with `<Image src="/about/matthew-fontana.webp" ... />`.

This is the single highest-leverage conversion improvement on the site. Faceless consulting About pages underperform significantly; the Airbnb Passport pattern that informed the page's design is grounded in research that says trust requires a face. Environmental shots (at a desk, in a coffee shop) tend to outperform studio headshots for solo-consultant credibility.

## Project History

Migrated from Blogger + Cloudinary to Next.js + Vercel (October 2025). See `docs/architecture.md` for full system details.

## Troubleshooting

### Build Errors

```bash
cd website && pnpm run build
```

Check for:
- TypeScript errors
- Missing images
- Invalid frontmatter
- Invalid categories

### Quality Review Failures

```bash
uv run tools/verify_content.py YYYY-MM-DD-slug --only post
```

Common issues:
- Description too short/long (need 150-160 chars)
- Invalid category (must be one of 7 options)
- Missing alt text on images
- Multiple H1 headings

### Vale Linting

Vale warnings are suggestions, not blockers. Focus on errors first.

## Contributing

This is a personal blog system. For questions or issues, see the migration documentation or architecture specs in `specs/`.

## License

Private project - not licensed for reuse.
