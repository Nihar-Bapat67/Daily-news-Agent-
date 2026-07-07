"""All tunable settings: sources, topics, keywords, scoring weights."""

TO_EMAIL = "niharbapat15@gmail.com"
DIGEST_SUBJECT = "Your AI Digest"
TIMEZONE_LABEL = "IST"

# How far back to look for stories (hours). 36h gives buffer for slow feeds.
MAX_AGE_HOURS = 36

# Stories per topic in the final email.
TOP_N_PER_TOPIC = 3

# ---------------------------------------------------------------------------
# Sources. kind: "rss" | "reddit" | "hn"
# weight: source credibility boost added to every story from it (0.0 - 2.0)
# ---------------------------------------------------------------------------
SOURCES = [
    # --- Tech press / magazines ---
    {"name": "TechCrunch AI",    "kind": "rss", "weight": 1.5,
     "url": "https://techcrunch.com/category/artificial-intelligence/feed/"},
    {"name": "The Verge AI",     "kind": "rss", "weight": 1.3,
     "url": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml"},
    {"name": "VentureBeat AI",   "kind": "rss", "weight": 1.2,
     "url": "https://venturebeat.com/category/ai/feed/"},
    {"name": "Wired AI",         "kind": "rss", "weight": 1.2,
     "url": "https://www.wired.com/feed/tag/ai/latest/rss"},
    {"name": "MIT Tech Review",  "kind": "rss", "weight": 1.4,
     "url": "https://www.technologyreview.com/feed/"},
    {"name": "Ars Technica AI",  "kind": "rss", "weight": 1.2,
     "url": "https://arstechnica.com/ai/feed/"},

    # --- Blogs ---
    {"name": "Hugging Face Blog", "kind": "rss", "weight": 1.4,
     "url": "https://huggingface.co/blog/feed.xml"},
    {"name": "Google AI Blog",    "kind": "rss", "weight": 1.4,
     "url": "https://blog.google/technology/ai/rss/"},
    {"name": "Simon Willison",    "kind": "rss", "weight": 1.3,
     "url": "https://simonwillison.net/atom/everything/"},

    # --- Medium tag feeds (low weight: lots of keyword-stuffed filler) ---
    {"name": "Medium: AI",        "kind": "rss", "weight": 0.3,
     "url": "https://medium.com/feed/tag/artificial-intelligence"},
    {"name": "Medium: LLM",       "kind": "rss", "weight": 0.3,
     "url": "https://medium.com/feed/tag/llm"},
    {"name": "Medium: AI Agents", "kind": "rss", "weight": 0.3,
     "url": "https://medium.com/feed/tag/ai-agents"},

    # --- Reddit: one combined multireddit request (separate requests get
    #     rate-limited to 429; the JSON API 403s entirely without OAuth) ---
    {"name": "Reddit AI subs", "kind": "rss", "weight": 1.1,
     "url": "https://www.reddit.com/r/MachineLearning+LocalLLaMA+artificial+singularity/top/.rss?t=day"},

    # --- Hacker News (front page + AI search, includes points) ---
    {"name": "Hacker News", "kind": "hn", "weight": 1.4},

    # --- Interview / podcast channels via YouTube RSS ---
    {"name": "Lex Fridman",   "kind": "rss", "weight": 1.6,
     "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCSHZKyawb77ixDdsGog4iWA"},
    {"name": "Dwarkesh Patel", "kind": "rss", "weight": 1.6,
     "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCZa18YV7qayTh-MRIrBhDpA"},
]

# ---------------------------------------------------------------------------
# Topics. Each keyword maps to a relevance weight; a story only qualifies for
# a topic if its keyword score is > 0. Keywords are matched (lowercase) in
# title + summary; title hits count double.
# ---------------------------------------------------------------------------
TOPICS = {
    "Agentic AI": {
        "agentic": 3, "ai agent": 3, "agents": 2, "autonomous": 2,
        "multi-agent": 3, "tool use": 2, "computer use": 2, "mcp": 2,
        "browser agent": 3, "coding agent": 3, "agent framework": 3,
        "orchestration": 1, "claude code": 2, "devin": 2, "operator": 1,
        "workflow automation": 2,
    },
    "LLMs & Machine Learning": {
        "llm": 3, "large language model": 3, "gpt": 2, "claude": 2,
        "gemini": 2, "llama": 2, "mistral": 2, "deepseek": 2, "qwen": 2,
        "transformer": 2, "fine-tun": 2, "training": 1, "inference": 2,
        "benchmark": 2, "open source model": 3, "open-source model": 3,
        "reasoning model": 3, "rag": 2, "embedding": 2, "quantiz": 2,
        "machine learning": 2, "neural network": 2, "diffusion": 1,
        "context window": 2, "hallucinat": 2, "reinforcement learning": 2,
    },
    "Recent AI Developments": {
        "launch": 2, "release": 2, "announce": 2, "unveil": 2, "debut": 2,
        "introduc": 2, "raises": 2, "funding": 2, "acquisition": 2,
        "partnership": 1, "openai": 2, "anthropic": 2, "google deepmind": 2,
        "deepmind": 2, "meta ai": 2, "nvidia": 2, "xai": 2, "regulation": 2,
        "ai act": 2, "breakthrough": 2, "state of the art": 2, "new model": 3,
        "ai chip": 2, "datacenter": 1, "safety": 1,
    },
    "Top AI Interviews": {
        "interview": 4, "podcast": 3, "in conversation": 3, "sits down": 3,
        "talks with": 3, "q&a": 3, "fireside": 3, "keynote": 2, "lecture": 2,
        # names of top AI people boost interview relevance strongly
        "sam altman": 4, "dario amodei": 4, "demis hassabis": 4,
        "yann lecun": 4, "andrej karpathy": 4, "ilya sutskever": 4,
        "geoffrey hinton": 4, "jensen huang": 4, "mustafa suleyman": 4,
        "andrew ng": 4, "fei-fei li": 4, "mira murati": 4,
        "greg brockman": 3, "sundar pichai": 3, "satya nadella": 3,
        "aidan gomez": 3, "noam shazeer": 3, "jeff dean": 3,
    },
}

# Sources whose every post is inherently an interview/podcast.
INTERVIEW_SOURCES = {"Lex Fridman", "Dwarkesh Patel"}

# A story only qualifies for "Top AI Interviews" if it contains one of these
# signals (or comes from an INTERVIEW_SOURCES channel). Names alone are not
# enough — otherwise every news article mentioning Sam Altman becomes an
# "interview".
INTERVIEW_SIGNALS = [
    "interview", "podcast", "in conversation", "sits down", "talks with",
    "q&a", "fireside", "keynote", "lecture", "episode",
]

# AI relevance gate: a story must match at least one of these regexes
# (title + summary) to qualify for ANY topic. Stops generic keywords like
# "release"/"launch" pulling in non-AI stories (OpenSSH releases, rocket
# launches, ...). Word boundaries matter: \bai\b won't match "said"/"email".
AI_GATE_PATTERNS = [
    r"\bai\b", r"\ba\.i\.\b", r"\bllms?\b", r"\bgpt", r"\bml\b",
    r"machine learning", r"deep learning", r"neural", r"language model",
    r"foundation model", r"generative", r"\bagents?\b", r"agentic",
    r"chatbot", r"transformer", r"diffusion model", r"\bcopilot\b",
    r"openai", r"anthropic", r"claude", r"gemini", r"deepmind",
    r"hugging ?face", r"mistral", r"llama", r"deepseek", r"qwen",
    r"\bgrok\b", r"\bxai\b", r"nvidia", r"\bcuda\b", r"fine-?tun",
    r"\brag\b", r"embedding", r"inference", r"reinforcement learning",
]

# Cap on keyword score so keyword-stuffed titles can't dominate real news.
KEYWORD_SCORE_CAP = 8.0

# ---------------------------------------------------------------------------
# Final score = topic_score + source weight + recency (0-2) + engagement (0-2)
# ---------------------------------------------------------------------------
RECENCY_MAX_POINTS = 2.0
ENGAGEMENT_MAX_POINTS = 2.0
ENGAGEMENT_SATURATION = 1000  # upvotes/points at which engagement maxes out
