"""Daily AI news digest: fetch -> score -> pick top 3 per topic -> email.

Usage:
  python main.py --dry-run            # print the digest, don't email
  python main.py --out digest.html    # also save the HTML for preview
  python main.py                      # send the email (needs GMAIL_* env vars)
"""

import argparse

from emailer import render_html, render_text, send_email
from fetchers import fetch_all
from scoring import pick_top


def main() -> None:
    parser = argparse.ArgumentParser(description="Daily AI news digest")
    parser.add_argument("--dry-run", action="store_true", help="print instead of emailing")
    parser.add_argument("--out", help="write the HTML digest to this file")
    args = parser.parse_args()

    print("Fetching sources...")
    stories = fetch_all()
    print(f"\n{len(stories)} stories fetched. Ranking...")
    sections = pick_top(stories)

    print()
    print(render_text(sections))

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(render_html(sections))
        print(f"HTML written to {args.out}")

    if not args.dry_run:
        send_email(sections)


if __name__ == "__main__":
    main()
