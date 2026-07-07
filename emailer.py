"""Render the digest as HTML and send it via Gmail SMTP."""

import os
import smtplib
from datetime import datetime, timedelta, timezone
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from html import escape

import config
from fetchers import Story

IST = timezone(timedelta(hours=5, minutes=30))

TOPIC_EMOJI = {
    "Agentic AI": "\U0001F916",              # robot
    "LLMs & Machine Learning": "\U0001F9E0",  # brain
    "Recent AI Developments": "\U0001F680",   # rocket
    "Top AI Interviews": "\U0001F399️",  # studio mic
}


def _story_html(story: Story) -> str:
    age = int(story.age_hours)
    meta = f"{escape(story.source)} &middot; {age}h ago"
    if story.engagement:
        meta += f" &middot; {story.engagement} points"
    summary = escape(story.summary[:220]) + ("&hellip;" if len(story.summary) > 220 else "")
    summary_html = f'<p style="margin:6px 0 0;color:#444;font-size:14px;line-height:1.5;">{summary}</p>' if summary else ""
    return f"""
    <div style="margin:0 0 18px;padding:14px 16px;background:#f7f7f8;border-radius:10px;">
      <a href="{escape(story.url)}" style="font-size:16px;font-weight:600;color:#1a56db;text-decoration:none;line-height:1.4;">{escape(story.title)}</a>
      <div style="margin-top:5px;color:#888;font-size:12px;">{meta}</div>
      {summary_html}
    </div>"""


def render_html(sections: dict[str, list[Story]]) -> str:
    today = datetime.now(IST).strftime("%A, %d %B %Y")
    parts = [f"""
    <div style="max-width:640px;margin:0 auto;font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;padding:24px 16px;">
      <h1 style="font-size:22px;margin:0 0 4px;">&#9889; Your AI Digest</h1>
      <p style="color:#888;margin:0 0 24px;font-size:13px;">{today} &middot; top stories from the last {config.MAX_AGE_HOURS}h</p>"""]
    for topic, stories in sections.items():
        emoji = TOPIC_EMOJI.get(topic, "")
        parts.append(f'<h2 style="font-size:17px;margin:26px 0 12px;border-bottom:2px solid #eee;padding-bottom:6px;">{emoji} {escape(topic)}</h2>')
        if not stories:
            parts.append('<p style="color:#999;font-size:14px;">Nothing notable in this window.</p>')
        for story in stories:
            parts.append(_story_html(story))
    parts.append("""
      <p style="color:#bbb;font-size:11px;margin-top:30px;">Sent automatically by your ai-news-digest agent.</p>
    </div>""")
    return "".join(parts)


def render_text(sections: dict[str, list[Story]]) -> str:
    lines = [f"YOUR AI DIGEST - {datetime.now(IST).strftime('%d %b %Y')}", ""]
    for topic, stories in sections.items():
        lines.append(f"== {topic} ==")
        if not stories:
            lines.append("  (nothing notable)")
        for s in stories:
            extra = f" [{s.engagement} pts]" if s.engagement else ""
            lines.append(f"  * {s.title} ({s.source}, {int(s.age_hours)}h ago{extra})")
            lines.append(f"    {s.url}")
        lines.append("")
    return "\n".join(lines)


def send_email(sections: dict[str, list[Story]]) -> None:
    sender = os.environ["GMAIL_ADDRESS"]
    password = os.environ["GMAIL_APP_PASSWORD"]
    to_email = os.environ.get("TO_EMAIL", config.TO_EMAIL)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"{config.DIGEST_SUBJECT} - {datetime.now(IST).strftime('%d %b %Y')}"
    msg["From"] = sender
    msg["To"] = to_email
    msg.attach(MIMEText(render_text(sections), "plain", "utf-8"))
    msg.attach(MIMEText(render_html(sections), "html", "utf-8"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as server:
        server.login(sender, password)
        server.sendmail(sender, [to_email], msg.as_string())
    print(f"Email sent to {to_email}")
