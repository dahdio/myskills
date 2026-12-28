#!/usr/bin/env python3
"""
Send the Goploraa Journal Desk Wave Approval Summary email via Resend API
using RESEND_API_KEY from environment or F:\\BestPlaces\\Goplora\\backend\\.env.

Usage:
  python send_approval_email.py --to goplora2027@gmail.com --subject "Goploraa Wave 1 Approval Summary" --markdown-file F:\\BestPlaces\\Goplora\\Research\\daily_approvals\\2026-12-24_wave1.md
  python send_approval_email.py --dry-run --to goplora2027@gmail.com --subject "Test" --markdown-file ...
"""

import argparse
import html
import json
import os
from pathlib import Path
import re
import sys
import urllib.request

DEFAULT_ENV_PATH = Path(r"F:\BestPlaces\Goplora\backend\.env")
DEFAULT_FROM = "Goploraa Journal Desk <hello@goploraa.com>"
DEFAULT_TO = "goplora2027@gmail.com"


def load_resend_config() -> tuple[str, str]:
    api_key = os.environ.get("RESEND_API_KEY", "").strip()
    from_addr = os.environ.get("EMAIL_FROM", "").strip()
    if (not api_key or not from_addr) and DEFAULT_ENV_PATH.is_file():
        for line in DEFAULT_ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k == "RESEND_API_KEY" and not api_key:
                api_key = v
            elif k == "EMAIL_FROM" and not from_addr:
                from_addr = v
    return api_key, (from_addr or DEFAULT_FROM)


def markdown_to_simple_html(md_text: str) -> str:
    lines = md_text.replace("\r\n", "\n").split("\n")
    out = []
    in_table = False
    in_list = False

    def inline_fmt(s: str) -> str:
        esc = html.escape(s)
        esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
        esc = re.sub(r"`([^`]+)`", r'<code style="background:#EFE9E2;padding:2px 5px;border-radius:4px;">\1</code>', esc)
        return esc

    for raw in lines:
        line = raw.strip()
        if not line:
            if in_table:
                out.append("</tbody></table>")
                in_table = False
            if in_list:
                out.append("</ul>")
                in_list = False
            continue

        if line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(re.match(r"^:?-{2,}:?$", c) for c in cells):
                continue
            if not in_table:
                out.append(
                    '<table width="100%" cellpadding="8" cellspacing="0" '
                    'style="border-collapse:collapse;font-size:12px;margin:14px 0;background:#FFFFFF;border:1px solid #E7DFD6;">'
                )
                out.append("<thead><tr style='background:#F4EFEA;text-align:left;'>")
                for c in cells:
                    out.append(f"<th style='border-bottom:1px solid #E7DFD6;'>{inline_fmt(c)}</th>")
                out.append("</tr></thead><tbody>")
                in_table = True
            else:
                out.append("<tr>")
                for c in cells:
                    out.append(f"<td style='border-bottom:1px solid #EFE9E2;vertical-align:top;'>{inline_fmt(c)}</td>")
                out.append("</tr>")
            continue

        if in_table:
            out.append("</tbody></table>")
            in_table = False

        if line.startswith("### "):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f"<h3 style='color:#14532D;margin:18px 0 6px 0;font-size:15px;'>{inline_fmt(line[4:])}</h3>")
        elif line.startswith("## "):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f"<h2 style='color:#1C1917;margin:22px 0 8px 0;font-size:18px;border-bottom:1px solid #E7DFD6;padding-bottom:6px;'>{inline_fmt(line[3:])}</h2>")
        elif line.startswith("# "):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f"<h1 style='color:#1C1917;margin:0 0 12px 0;font-size:22px;'>{inline_fmt(line[2:])}</h1>")
        elif line.startswith("- ") or line.startswith("* "):
            if not in_list:
                out.append("<ul style='margin:8px 0 12px 18px;padding:0;'>")
                in_list = True
            out.append(f"<li style='margin:4px 0;line-height:1.5;'>{inline_fmt(line[2:])}</li>")
        else:
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f"<p style='margin:8px 0;line-height:1.6;color:#3F3A36;'>{inline_fmt(line)}</p>")

    if in_table:
        out.append("</tbody></table>")
    if in_list:
        out.append("</ul>")

    body_inner = "\n".join(out)
    return f"""<!DOCTYPE html>
<html>
<body style="margin:0;padding:20px;background:#F4EFEA;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;color:#1C1917;">
  <div style="max-width:760px;margin:0 auto;background:#FAF7F4;border:1px solid #E7DFD6;border-radius:20px;overflow:hidden;">
    <div style="background:#14532D;padding:20px 24px;color:#FFFFFF;">
      <div style="font-size:11px;font-weight:800;letter-spacing:0.08em;color:#BBF7D0;">GOPLORAA JOURNAL NEWSROOM · APPROVAL GATE</div>
      <div style="font-size:20px;font-weight:800;margin-top:4px;">Daily Wave Approval Summary</div>
    </div>
    <div style="padding:22px 24px;font-size:14px;">
      {body_inner}
      <hr style="border:none;border-top:1px solid #E7DFD6;margin:20px 0;" />
      <p style="font-size:12px;color:#78716C;margin:0;">
        Nothing has been pushed to <code>main</code> yet. Reply in Antigravity with:
        <strong>approve all</strong>, <strong>approve Wave 1 only</strong>, <strong>kill Cluster C</strong>, or <strong>publish now</strong>.
      </p>
    </div>
  </div>
</body>
</html>"""


def main():
    parser = argparse.ArgumentParser(description="Send Goploraa Journal Approval Summary email via Resend.")
    parser.add_argument("--to", default=DEFAULT_TO, help="Recipient email address")
    parser.add_argument("--subject", required=True, help="Email subject line")
    parser.add_argument("--markdown-file", required=True, help="Path to Markdown approval summary file")
    parser.add_argument("--dry-run", action="store_true", help="Render HTML without sending")
    args = parser.parse_args()

    md_path = Path(args.markdown_file)
    if not md_path.is_file():
        print(f"ERROR: Markdown file not found: {md_path}")
        sys.exit(1)

    md_text = md_path.read_text(encoding="utf-8")
    html_body = markdown_to_simple_html(md_text)
    api_key, from_addr = load_resend_config()

    if args.dry_run:
        print(f"DRY RUN OK | from={from_addr} | to={args.to} | subject={args.subject} | html_bytes={len(html_body)} | key_loaded={bool(api_key)}")
        return

    if not api_key:
        print("ERROR: RESEND_API_KEY not found in environment or backend/.env")
        sys.exit(1)

    payload = json.dumps(
        {
            "from": from_addr,
            "to": [args.to],
            "subject": args.subject,
            "html": html_body,
            "text": md_text,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "GoploraaJournalDesk/2.0",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            resp_body = resp.read().decode("utf-8", errors="ignore")
            print(f"Resend HTTP {resp.status} -> {args.to}: {resp_body}")
    except Exception as exc:
        print(f"Resend ERROR: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
