"""Find new vllm-project/vllm issues that suit Davis's contribution plan.

Run by .github/workflows/watch.yml every 30 minutes. Matching issues are
posted as one digest issue in this repo, which @-mentions the owner so
GitHub sends an email / mobile push. state.json lists the issues already
posted; it is committed only when a digest goes out.

Local dry run on an exported list:  python watch.py --dry-run issues.json

Other projects reuse this file with their own config (see sglang_watch.py):
a config is a dict with repo, name, state, threshold, tracks, penalties,
bonus and note.
"""

import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

REPO = "vllm-project/vllm"
STATE = "state.json"
THRESHOLD = 4
LOOKBACK_H = 24  # re-scan a day so delayed cron runs miss nothing

# (track, points, why) matched against the title + label names only:
# issue bodies carry environment dumps that mention CUDA/ROCm on every bug.
TRACKS = [
    ("★ Parsers", 3, "start-here area: isolated, tests need no GPU",
     r"tool[ _-]?(call|pars|choice)|function[ _-]?call|reasoning[ _-]?pars"
     r"|reasoning_(content|tokens)|<think>|\bparser\b|harmony"),
    ("★ OpenAI API", 3, "start-here area: spec defines the expected behaviour",
     r"openai|chat/completions|/v1/|responses api|\bresponses\b|completions"
     r" api|api[ _-]server|\bfrontend\b|protocol|pydantic|status code|http "
     r"\d{3}|\b4\d\d\b|\bsse\b|logprobs|response_format|tool_choice|\bcli\b"),
    ("★ Rust frontend", 3, "start-here area: parity gaps, separate crates",
     r"\brust\b|vllm-rs|\bgrpc\b"),
    ("Scheduler / KV cache", 3, "stretch, career focus; core files: "
     "reproduce and discuss before patching",
     r"schedul|preempt|prefix[ _-]?cach|kv[ _-]?cache[ _-]?(manag|alloc|"
     r"evict|usage|block)|block[ _-]?pool|chunked[ _-]?prefill|priority"),
    ("Disaggregation / KV transfer", 3, "stretch, career focus: "
     "distributed serving",
     r"disaggregat|\bp/d\b|\bpd\b|kv[ _-]?connector|nixl|lmcache|mooncake|"
     r"kv[ _-]?offload|kv[ _-]?transfer|multi[ _-]?node"),
    ("Observability", 3, "career focus: metrics and profiling, low blast "
     "radius", r"metric|prometheus|profiler|nsight|tracing|opentelemetry|"
     r"\botel\b|observab|stat[ _-]?logger"),
    ("Spec decode", 1, "career focus", r"specul|eagle|\bmtp\b|draft"),
    ("Model implementation", 1, "start-here area, needs a GPU",
     r"new[ _-]model|model support|support .{1,40} model"),
]
PENALTIES = [
    (-2, "kernel work (later)", r"kernel|cutlass|\bptx\b|triton|deepgemm|"
     r"flashinfer|flash[ _-]?attn|fp8|nvfp4|mxfp4|int4|int8|awq|gptq|"
     r"marlin|illegal memory|\bxid\b|\bsm\d{2,3}\b"),
    (-3, "other hardware", r"rocm|\bamd\b|\bxpu\b|\btpu\b|\bhpu\b|gaudi|"
     r"neuron|ascend|\bmi\d{3}|gfx\d|intel|power9|s390"),
    (-3, "not actionable", r"^\s*\[(rfc|tracking|roadmap|release|ci failure|"
     r"ci|doc|docs|installation|misc)\]"),
    (-1, "question", r"^\s*\[usage\]"),
    (-3, "reporter is fixing it", r"^\s*\[bugfix\]"),
]
# Checked in the body: the reporter already has (or promises) a fix.
TAKEN = re.compile(
    r"i('| a)m (working|happy to|going to)|i will (submit|open|send)|"
    r"i('d| would) like to (work|fix|submit)|(opened|submitted|draft|see|"
    r"fix(ed)? (in|by)) (a )?(pr|pull request)\b|\bpr #?\d{5}|pull/\d{5}|"
    r"proposed fix|fix is in", re.I)
BONUS = [
    (1, "bug report", r"^\s*\[bug"),
    (2, "maintainers want help", r"good first issue|help wanted"),
]


def score(issue, cfg=None):
    cfg = cfg or VLLM
    labels = " ".join(lb["name"] for lb in issue.get("labels", []))
    text = f"{issue['title']} {labels}".lower()
    pts, why, tracks = 0, [], []
    for track, p, reason, rx in cfg["tracks"]:
        if re.search(rx, text):
            pts += p
            tracks.append(track)
            why.append(reason)
    if not tracks:
        return 0, [], []
    for p, reason, rx in cfg["penalties"] + cfg["bonus"]:
        if re.search(rx, text):
            pts += p
            why.append(f"{p:+d} {reason}")
    if TAKEN.search(issue.get("body") or ""):
        pts -= 3
        why.append("-3 reporter mentions a fix/PR")
    return pts, tracks, why


def gh(path, params=None):
    url = f"https://api.github.com{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def post(path, body):
    req = urllib.request.Request(
        f"https://api.github.com{path}", data=json.dumps(body).encode(),
        method="POST", headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def fetch_new(since, repo=REPO):
    q = (f"repo:{repo} is:issue is:open no:assignee "
         f"created:>={since.strftime('%Y-%m-%dT%H:%M:%SZ')}")
    items = []
    for page in range(1, 6):
        res = gh("/search/issues", {"q": q, "sort": "created",
                                    "order": "desc", "per_page": 100,
                                    "page": page})
        items += res["items"]
        if len(res["items"]) < 100:
            break
    return items


def already_posted(cfg, since):
    """Issue numbers named in this repo's recent digests, so a lost
    state-file commit can't cause a repeat."""
    rx = re.compile(rf"github\.com/{re.escape(cfg['repo'])}/issues/(\d+)")
    found = set()
    for page in range(1, 4):
        res = gh(f"/repos/{os.environ['GITHUB_REPOSITORY']}/issues",
                 {"state": "all", "since": since.strftime("%Y-%m-%dT%H:%M:%SZ"),
                  "per_page": 100, "page": page})
        for d in res:
            found |= {int(n) for n in rx.findall(d.get("body") or "")}
        if len(res) < 100:
            break
    return found


def pr_count(repo, number):
    """PRs that reference the issue: (total, open)."""
    prs = {}
    for page in range(1, 4):
        res = gh(f"/repos/{repo}/issues/{number}/timeline",
                 {"per_page": 100, "page": page})
        for e in res:
            src = (e.get("source") or {}).get("issue") or {}
            if e.get("event") == "cross-referenced" and "pull_request" in src:
                prs[src["html_url"]] = src["state"] == "open"
        if len(res) < 100:
            break
    return len(prs), sum(prs.values())


def prs(issue):
    total, open_ = issue["prs"]
    return f"{total} total ({open_} open)"


def when(iso):
    """'2026-12-21T14:16:09Z' -> '21 Dec 2026, 14:16 UTC'."""
    t = datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ")
    return f"{t.day} {t:%b %Y, %H:%M} UTC"


def issues_word(n, name):
    return f"{n} new {name} issue{'s' if n != 1 else ''}"


STEPS = ("Before starting an issue:\n\n"
         "1. Check that no PR already references it.\n"
         "2. Comment on the issue to claim it.")


def digest(hits, owner, cfg=None):
    cfg = cfg or VLLM
    rows = "\n".join(
        f"| {n} | {s} | {when(i['created_at'])} | "
        f"[#{i['number']}]({i['html_url']}) {i['title'][:110]} | "
        f"{prs(i)} | "
        f"{', '.join(t)} | {'<br>'.join(w)} |"
        for n, (s, i, t, w) in enumerate(hits, 1))
    verb = "fits" if len(hits) == 1 else "fit"
    return (f"@{owner}, {issues_word(len(hits), cfg['name'])} {verb} your "
            "contribution plan. Issues with the fewest PRs come first, then "
            "those with the highest score.\n\n"
            "| No. | Score | Created | Issue | PRs | Track | Why |\n"
            "|---|---|---|---|---|---|---|\n"
            f"{rows}\n\n"
            f"{cfg['note']}\n\n{STEPS}")


def main(cfg=None):
    cfg = cfg or VLLM
    threshold, state = cfg["threshold"], cfg["state"]
    if "--dry-run" in sys.argv:
        issues = json.load(open(sys.argv[-1]))
        hits = sorted(((*score(i, cfg)[:1], i, *score(i, cfg)[1:])
                       for i in issues), key=lambda h: -h[0])
        for s, i, t, w in hits:
            if s >= threshold:
                print(f"{s:2d} #{i['number']} {i['title'][:80]}  [{', '.join(t)}]")
        print(sum(h[0] >= threshold for h in hits), "of", len(issues))
        return
    now = datetime.now(timezone.utc)
    posted = set(json.load(open(state))["posted"]) if os.path.exists(state) \
        else set()
    hits = []
    posted |= already_posted(cfg, now - timedelta(hours=LOOKBACK_H + 24))
    for i in fetch_new(now - timedelta(hours=LOOKBACK_H), cfg["repo"]):
        if i["number"] in posted or "pull_request" in i:
            continue
        s, t, w = score(i, cfg)
        if s >= threshold:
            hits.append((s, i, t, w))
    print(f"{len(hits)} new match(es)")
    if not hits:
        return
    for _, i, _, _ in hits:
        i["prs"] = pr_count(cfg["repo"], i["number"])
    hits.sort(key=lambda h: (h[1]["prs"][0], -h[0]))  # unclaimed first
    slot = now.replace(minute=now.minute // 30 * 30, second=0, microsecond=0)
    owner = os.environ["GITHUB_REPOSITORY"].split("/")[0]
    post(f"/repos/{os.environ['GITHUB_REPOSITORY']}/issues", {
        "title": f"{issues_word(len(hits), cfg['name'])} for you "
                 f"({slot.day} {slot:%b %Y, %H:%M} UTC)",
        "body": digest(hits, owner, cfg)})
    posted |= {i["number"] for _, i, _, _ in hits}
    json.dump({"posted": sorted(posted)[-2000:]}, open(state, "w"))


VLLM = dict(
    repo=REPO, name="vLLM", state=STATE, threshold=THRESHOLD, tracks=TRACKS,
    penalties=PENALTIES, bonus=BONUS,
    note="★ marks a start-here area from the vLLM architecture map.")

if __name__ == "__main__":
    main()
