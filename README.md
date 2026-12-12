# Release Radar

Helps a solutions engineer keep customers current on new product releases.
Each month it reads new releases, builds a needs profile per priority account,
matches releases to needs, and drafts short emails into a review queue.
A human approves every draft. Nothing is sent automatically.

All data in `data/` is fictional.

## Setup

1. Install [uv](https://docs.astral.sh/uv/) (no admin rights needed).
2. From this folder, create the environment and install packages:
   ```bash
   uv sync
   ```
   (Without uv: `python3.12 -m venv .venv` then `.venv/bin/pip install -r requirements.txt`.)
3. Copy `.env.example` to `.env` and put your Anthropic API key in `.env`.
   `.env` is ignored by git, so your key is never committed.

See `CLAUDE.md` for the full design.
