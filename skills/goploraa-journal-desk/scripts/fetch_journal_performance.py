#!/usr/bin/env python3
"""
Fetch live Goploraa Journal engagement, reading-pattern, reaction, comment, affiliate-click,
and AI-citation performance insights with Rule 7 Minimum Sample enforcement
(min 300 sessions/views AND min 30 AI citations before changing headline strategy).

Usage:
  python fetch_journal_performance.py
"""

import json
import urllib.request

INSIGHTS_URL = "https://goploraa.onrender.com/api/journal/insights?limit=50"
MIN_SESSIONS = 300
MIN_AI_CITATIONS = 30


def main():
    req = urllib.request.Request(
        INSIGHTS_URL,
        headers={"User-Agent": "GoploraaJournalDesk/2.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"Journal insights unavailable yet ({exc}). Continue with Stage 1 research.")
        return

    rows = data.get("insights", [])
    print(f"=== Goploraa Journal Engagement & AI Citation Insights ({len(rows)} tracked) ===")
    print(
        f"Rule 7 Sample Guardrail: Do NOT change headline strategy unless views >= {MIN_SESSIONS} "
        f"AND ai_citations >= {MIN_AI_CITATIONS}."
    )
    if not rows:
        print("No live engagement rows recorded yet. Data populates automatically as readers visit /journal.")
        return

    actionable = 0
    for r in rows:
        views = int(r.get("views", 0) or 0)
        ai_cites = int(r.get("ai_citation_visits", 0) or 0)
        meets_sample = views >= MIN_SESSIONS and ai_cites >= MIN_AI_CITATIONS
        if meets_sample:
            actionable += 1
        tag = "[ACTIONABLE]" if meets_sample else "[LOW SAMPLE: DO NOT CHANGE STRATEGY]"
        print(
            f"- {tag} [{r['lang']}] {r['slug']} | views={views} | avg_read={r['avg_read_seconds']}s | "
            f"scroll_75%+={r['completion_rate_pct']}% | upvotes={r['upvotes']} | "
            f"reactions={r['total_reactions']} | comments={r['comment_count']} | "
            f"aff_clicks={r['affiliate_clicks']} | ai_citations={ai_cites} "
            f"({r.get('top_ai_sources') or 'none'})"
        )

    print(f"\nSummary: {actionable}/{len(rows)} post(s) meet Rule 7 minimum sample threshold.")


if __name__ == "__main__":
    main()
