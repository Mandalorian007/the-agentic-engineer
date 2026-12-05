# Verify Setup

Run `uv run tools/setup_check.py` to validate the local environment.

It checks:
- Python dependencies (uv virtual environment, Vale prose linter)
- Node dependencies and version
- Configuration files (`.env.local`, `blog-config.yaml`)
- OpenAI API key (optional, only for `tools/generate_embedding.py`)
- Blog configuration (name, domain, the 7 categories)
- Next.js website presence and configuration
- A build test

Note that it runs a production build at the end, so stop `pnpm dev` first.

## Environment variables

Local values are stored in Infisical (`dev`, folders `/` and `/website`) and
injected by `tools/with-secrets <command>` and by `pnpm dev` in `website/`.
The lists below are the variable names; a `.env.local` file is the fallback.

### Root `.env.local` — Python tooling

```bash
# Optional: image embedding generation only.
OPENAI_API_KEY=xxx

# Twitter/X, for the daily post-to-twitter workflow.
TWITTER_API_KEY=xxx
TWITTER_API_KEY_SECRET=xxx
TWITTER_ACCESS_TOKEN=xxx
TWITTER_ACCESS_TOKEN_SECRET=xxx
```

### `website/.env.local` — Next.js

See `website/.env.example` for the full annotated list.

```bash
PREVIEW_UNPUBLISHED=true    # show scheduled posts locally
```

`SHADCNBLOCKS_API_KEY` is needed only when pulling a new Pro block through the
registry in `website/components.json`. The site builds and runs without it.

## Deployment targets

These live outside the repo and no local check can see them.

**Vercel** (Production): no secrets needed.
Leave `PREVIEW_UNPUBLISHED` unset here, or scheduled content becomes public.

**Vercel** (Preview): set `PREVIEW_UNPUBLISHED=true` so a preview deploy can
render scheduled posts. Those pages are noindex either way.

**GitHub Actions secrets**: the four Twitter values.
