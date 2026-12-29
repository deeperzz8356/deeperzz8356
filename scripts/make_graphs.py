"""Draw assets/activity.svg from your real GitHub contributions (last 52 weeks)."""
import datetime, json, os, urllib.request

USER = "deeperzz8356"
QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{contributionCount date}}}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if "errors" in body:
        raise SystemExit(body["errors"])
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def draw(cal):
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    top = max(weeks) or 1
    step = 780 / max(len(weeks) - 1, 1)
    pts = [(40 + i * step, 190 - v / top * 110) for i, v in enumerate(weeks)]
    line = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"{line} L{pts[-1][0]:.1f},190 L40,190 Z"
    start = cal["weeks"][0]["contributionDays"][0]["date"]
    today = datetime.date.today().isoformat()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="230" viewBox="0 0 860 230" font-family="Segoe UI,Arial,sans-serif">
<style>
.l{{stroke-dasharray:1;animation:d 2.5s ease-out both}} .a{{animation:f 1.5s 1.5s both}}
@keyframes d{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}} @keyframes f{{from{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.l,.a{{animation:none}}}}
</style>
<rect width="860" height="230" rx="14" fill="#0d1117" stroke="#30363d"/>
<text x="40" y="38" fill="#e6edf3" font-size="18" font-weight="600">Weekly contributions</text>
<text x="820" y="38" fill="#8b949e" font-size="13" text-anchor="end">{cal['totalContributions']} in the last year · peak week {max(weeks)}</text>
<path d="M40 80H820M40 135H820M40 190H820" stroke="#21262d"/>
<path class="a" d="{area}" fill="#2dd4bf" opacity=".18"/>
<path class="l" d="{line}" pathLength="1" fill="none" stroke="#2dd4bf" stroke-width="2.5" stroke-linejoin="round"/>
<text x="40" y="214" fill="#8b949e" font-size="12">{start}</text>
<text x="820" y="214" fill="#8b949e" font-size="12" text-anchor="end">{today}</text>
</svg>"""


if __name__ == "__main__":
    with open("assets/activity.svg", "w", encoding="utf-8") as f:
        f.write(draw(fetch()))
