"""Score stories against topics and pick the best N per topic."""

import math
import re

import config
from fetchers import Story


_AI_GATE = [re.compile(p) for p in config.AI_GATE_PATTERNS]


def _passes_ai_gate(story: Story) -> bool:
    if story.source in config.INTERVIEW_SOURCES:
        return True
    text = f"{story.title} {story.summary}".lower()
    return any(p.search(text) for p in _AI_GATE)


def _keyword_score(story: Story, keywords: dict) -> float:
    title = story.title.lower()
    summary = story.summary.lower()
    score = 0.0
    for kw, weight in keywords.items():
        if kw in title:
            score += weight * 2       # title hits matter most
        elif kw in summary:
            score += weight
    return min(score, config.KEYWORD_SCORE_CAP)


def _recency_points(story: Story) -> float:
    freshness = max(0.0, 1.0 - story.age_hours / config.MAX_AGE_HOURS)
    return freshness * config.RECENCY_MAX_POINTS


def _engagement_points(story: Story) -> float:
    if story.engagement <= 0:
        return 0.0
    ratio = math.log1p(story.engagement) / math.log1p(config.ENGAGEMENT_SATURATION)
    return min(1.0, ratio) * config.ENGAGEMENT_MAX_POINTS


def score_topics(stories: list[Story]) -> None:
    """Attach topic -> final score for every topic a story qualifies for."""
    for story in stories:
        if not _passes_ai_gate(story):
            continue
        base = story.source_weight + _recency_points(story) + _engagement_points(story)
        text = f"{story.title} {story.summary}".lower()
        for topic, keywords in config.TOPICS.items():
            kw = _keyword_score(story, keywords)
            if topic == "Top AI Interviews":
                # podcast channels: every episode counts as an interview;
                # everything else must contain an explicit interview signal
                if story.source in config.INTERVIEW_SOURCES:
                    kw = max(kw, 4.0)
                elif not any(sig in text for sig in config.INTERVIEW_SIGNALS):
                    continue
            if kw > 0:
                story.topics[topic] = kw + base


_STOPWORDS = {"the", "a", "an", "of", "to", "in", "on", "for", "and", "with", "is", "at", "by"}


def _title_key(title: str) -> frozenset:
    words = re.findall(r"[a-z0-9]+", title.lower())
    return frozenset(w for w in words if w not in _STOPWORDS)


def _is_duplicate(story: Story, picked: list[Story]) -> bool:
    key = _title_key(story.title)
    for other in picked:
        if story.url == other.url:
            return True
        other_key = _title_key(other.title)
        union = key | other_key
        if union and len(key & other_key) / len(union) > 0.6:
            return True
    return False


def pick_top(stories: list[Story]) -> dict[str, list[Story]]:
    """Top N stories per topic; a story appears in at most one topic section."""
    score_topics(stories)
    picked_all: list[Story] = []
    result: dict[str, list[Story]] = {}

    # Interviews first (rarest category), then the rest in config order.
    order = ["Top AI Interviews"] + [t for t in config.TOPICS if t != "Top AI Interviews"]
    for topic in order:
        candidates = sorted(
            (s for s in stories if topic in s.topics),
            key=lambda s: s.topics[topic],
            reverse=True,
        )
        chosen = []
        # Pass 1 enforces source diversity (one story per source per topic);
        # pass 2 relaxes it only if the section couldn't be filled otherwise.
        for allow_same_source in (False, True):
            for story in candidates:
                if len(chosen) >= config.TOP_N_PER_TOPIC:
                    break
                if _is_duplicate(story, picked_all):
                    continue
                if not allow_same_source and any(c.source == story.source for c in chosen):
                    continue
                chosen.append(story)
                picked_all.append(story)
        result[topic] = chosen

    # restore config order for display
    return {topic: result[topic] for topic in config.TOPICS}
