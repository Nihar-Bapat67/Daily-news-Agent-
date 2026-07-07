# AI News Digest Agent

A small agent that scans AI news sources every morning, picks the **top 3 stories
per topic**, and emails a digest to your inbox at **8:00 AM IST** via GitHub Actions.

## Topics

1. **Agentic AI** — agents, tool use, MCP, coding agents, multi-agent systems
2. **LLMs & Machine Learning** — new models, benchmarks, fine-tuning, open source
3. **Recent AI Developments** — launches, funding, big-lab news, regulation
4. **Top AI Interviews** — podcasts/interviews with people like Altman, Amodei, Karpathy, Hassabis (Lex Fridman & Dwarkesh Patel channels tracked directly)

## Sources

TechCrunch AI, The Verge AI, VentureBeat AI, Wired AI, MIT Tech Review, Ars Technica,
Hugging Face blog, Google AI blog, Simon Willison, Medium (AI/LLM/agents tags),
Reddit (r/MachineLearning, r/LocalLLaMA, r/artificial, r/singularity),
Hacker News, and YouTube RSS for interview channels.

> **Why no X/Twitter?** X killed free API access and blocks scrapers; there is no
> reliable free way to pull tweets. Reddit + HN surface the same viral stories.

## How ranking works (no LLM key needed)

Each story gets: `keyword relevance` (per topic, title hits ×2) + `source weight`
+ `recency` (0–2 pts, decays over 36h) + `engagement` (0–2 pts, log of
upvotes/HN points). Top 3 per topic, deduplicated across topics.
All knobs live in [config.py](config.py).

## Run locally

```powershell
python -m venv venv
venv\Scripts\pip install -r requirements.txt
venv\Scripts\python main.py --dry-run --out digest.html   # preview, no email
```

To actually send from your machine:

```powershell
$env:GMAIL_ADDRESS = "youraddress@gmail.com"
$env:GMAIL_APP_PASSWORD = "xxxx xxxx xxxx xxxx"
venv\Scripts\python main.py
```

## One-time setup for the daily 8 AM email

### 1. Create a Gmail app password (~5 min)

1. Go to <https://myaccount.google.com/security> and turn on **2-Step Verification** (required).
2. Go to <https://myaccount.google.com/apppasswords>.
3. Create an app password named `ai-digest` and copy the 16-character password.

### 2. Push this folder to GitHub

```powershell
git init
git add .
git commit -m "AI news digest agent"
gh repo create ai-news-digest --private --source . --push
```

### 3. Add repo secrets

On GitHub: **Settings → Secrets and variables → Actions → New repository secret**

| Secret | Value |
|---|---|
| `GMAIL_ADDRESS` | the Gmail address that sends the digest |
| `GMAIL_APP_PASSWORD` | the 16-char app password from step 1 |

(The recipient `niharbapat15@gmail.com` is set in `config.py`; override with a
`TO_EMAIL` env var if needed.)

### 4. Test it

Go to the **Actions** tab → *Daily AI Digest* → **Run workflow**. You should get
the email within ~2 minutes. After that it runs automatically every day at
8:00 AM IST (`30 2 * * *` UTC cron).

> Note: GitHub schedules can drift 5–15 minutes under load — normal for free runners.

## Tuning

- Add/remove sources or change credibility weights → `SOURCES` in `config.py`
- Change topics/keywords → `TOPICS` in `config.py`
- More/fewer stories per topic → `TOP_N_PER_TOPIC`
- Look-back window → `MAX_AGE_HOURS`
