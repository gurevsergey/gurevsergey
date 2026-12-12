import datetime as dt
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
TODAY = dt.datetime.now(dt.timezone.utc).date()
LOGIN = "gurevsergey"
KEYS = ("totalCommitContributions", "totalIssueContributions", "totalPullRequestContributions", "totalPullRequestReviewContributions")
QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalIssueContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

def graphql(query, variables):
    req = Request("https://api.github.com/graphql",
                  data=json.dumps({"query": query, "variables": variables}).encode(),
                  headers={"Authorization": "Bearer "+os.environ["GH_TOKEN"],
                           "Content-Type": "application/json", "User-Agent": "profile-activity"})
    with urlopen(req, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError("GitHub GraphQL returned errors")
    return result["data"]["user"]

def fetch():
    user = graphql("query($login: String!) { user(login: $login) { createdAt } }", {"login": LOGIN})
    start = dt.date.fromisoformat(user["createdAt"][:10])
    cursor = start
    days = {}
    metrics = [0]*4
    total = 0
    while cursor <= TODAY:
        end = min(cursor + dt.timedelta(days=364), TODAY)
        variables = {"login": LOGIN, "from": cursor.isoformat()+"T00:00:00Z",
                     "to": end.isoformat()+"T23:59:59Z"}
        collection = graphql(QUERY, variables)["contributionsCollection"]
        cal = collection["contributionCalendar"]
        part = {dt.date.fromisoformat(d["date"]): d["contributionCount"]
                for w in cal["weeks"] for d in w["contributionDays"]
                if cursor <= dt.date.fromisoformat(d["date"]) <= end}
        if len(part) != (end-cursor).days+1:
            raise RuntimeError("Incomplete contribution calendar")
        days.update(part)
        total += cal["totalContributions"]
        metrics = [v+collection[k] for v,k in zip(metrics,KEYS)]
        cursor = end+dt.timedelta(days=1)
    counts = [days[start+dt.timedelta(days=i)] for i in range((TODAY-start).days+1)]
    if not total and not any(metrics):
        raise RuntimeError("All contribution totals are zero; check token visibility")
    longest = run = 0
    for count in counts:
        run = run+1 if count else 0
        longest = max(longest, run)
    current = 0
    for count in reversed(counts if counts[-1] else counts[:-1]):
        if not count:
            break
        current += 1
    recent = ([0]*364 + counts)[-364:]
    return total, current, longest, recent, metrics


def render(theme, data=None):
    dark = theme == "dark"
    bg, fg, muted, accent, border = (
        ("#111820", "#e6edf3", "#a5b1bd", "#9bd4d1", "#34454e") if dark else
        ("#f6f8fa", "#24292f", "#57606a", "#276b70", "#c7d2d7"))
    total, current, longest, counts, metrics = data if data is not None else ("—", "—", "—", [], ["—"]*4)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="264" viewBox="0 0 720 264" font-family="system-ui,sans-serif"><title>GitHub contribution streak, all-time totals, recent 52 weeks</title><style>@media(prefers-reduced-motion:reduce){{.pulse{{display:none}}}}</style>',
         f'<rect x="1" y="1" width="718" height="262" rx="7" fill="{bg}" stroke="{border}"/>',
         f'<text x="22" y="26" font-size="12" font-family="monospace" fill="{accent}">ENGINEERING ACTIVITY</text>',
         f'<text x="698" y="26" text-anchor="end" font-size="11" fill="{muted}">ALL TIME</text>',
         f'<path d="M240 42V131 M480 42V131" stroke="{border}"/>',
         f'<circle cx="360" cy="83" r="35" fill="none" stroke="{border}" stroke-width="2"/>',
         f'<circle cx="360" cy="83" r="35" fill="none" stroke="{accent}" stroke-width="2"/>']
    if data is not None and current:
        s.append(f'<circle class="pulse" cx="360" cy="83" r="35" fill="none" stroke="{accent}" stroke-width="1"><animate attributeName="r" values="35;43" dur="2.8s" repeatCount="indefinite"/><animate attributeName="opacity" values=".5;0" dur="2.8s" repeatCount="indefinite"/></circle>')
    for x, value, label in [(120,total,"Total contributions"),(360,current,"Current streak"),(600,longest,"Longest streak")]:
        s.append(f'<text x="{x}" y="95" text-anchor="middle" font-size="32" font-weight="600" fill="{accent if x==360 else fg}">{value}</text>')
        s.append(f'<text x="{x}" y="137" text-anchor="middle" font-size="13" fill="{muted}">{label}</text>')
    s.append(f'<path d="M22 148H698" stroke="{border}"/>')
    colors = [accent, "#d3aa72" if dark else "#945b21", "#a6badb" if dark else "#455e91", muted]
    peak = max(metrics, default=0) if data is not None else 0
    for i, (label, value, color) in enumerate(zip(("COMMITS", "ISSUES", "PULL REQUESTS", "CODE REVIEWS"), metrics, colors)):
        x = 22+i*173
        s.append(f'<text x="{x}" y="168" font-size="11" font-family="monospace" fill="{muted}">{label}</text>')
        s.append(f'<text x="{x}" y="196" font-size="25" font-weight="600" fill="{color}">{value}</text>')
        s.append(f'<rect x="{x}" y="207" width="150" height="4" rx="2" fill="{border}"/>')
        if peak and value:
            width = 150*value/peak
            s.append(f'<rect x="{x}" y="207" width="{width:.2f}" height="4" rx="2" fill="{color}"/>')
    palette = ["#1d2a32","#29434b","#45767b","#86b9bb"] if dark else ["#e5ebee","#b5d3d2","#6da4a5","#276b70"]
    if counts:
        for i in range(52):
            n = sum(counts[i*7:(i+1)*7])
            color = palette[0 if n==0 else 1 if n<5 else 2 if n<15 else 3]
            s.append(f'<rect x="{20+i*12.85:.2f}" y="231" width="9" height="8" rx="2" fill="{color}"/>')
    note = "LAST 52 WEEKS · GITHUB API · "+TODAY.isoformat() if data is not None else "AWAITING FIRST SUCCESSFUL UPDATE"
    s.append(f'<text x="22" y="255" font-family="monospace" font-size="9" fill="{muted}">{note}</text></svg>')
    return "".join(s)+"\n"

if __name__ == "__main__":
    data = fetch()
    for theme in ("dark", "light"):
        (ROOT/"assets"/f"streak-{theme}.svg").write_text(render(theme, data), encoding="utf-8")
