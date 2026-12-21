"""Find new ai-dynamo/dynamo issues that suit Davis's contribution plan.

Same engine as watch.py (vLLM); only the scoring config differs. Run by
.github/workflows/dynamo.yml every 30 minutes.

Tracks come from the Dynamo architecture map: the ★ start-here boxes and the
career plan's distributed-inference direction (KV routing, disaggregation,
fault tolerance, observability). The map's 🔒 boxes need a DEP
(contribution-flow.mdx), so issues there score lower. `[CONTRIBUTION]`
issues are proposals by someone who intends to do the work, so they score
lower too.

One addition to the engine: older issues newly labelled `good first issue` or
`help wanted` are also fetched, and those labels alone clear the threshold.

Local dry run on an exported list:
  gh issue list -R ai-dynamo/dynamo --limit 300 \
      --json number,title,labels,body > issues.json
  python dynamo_watch.py --dry-run issues.json
"""

import watch

REPO = "ai-dynamo/dynamo"
HELP_LABELS = ("good first issue", "help wanted")

# Matched against the title + label names. Dynamo labels issues by area
# (frontend, router, backend::*), so label-only tracks are worth less.
TRACKS = [
    ("★ Newcomer label", 8, "maintainers want help",
     r"good first issue|help wanted"),
    ("★ API conversions", 3, "start-here: per-API request/response "
     "conversion; public API changes stay additive",
     r"openai|anthropic|/v1/|chat/completions|\bresponses\b|completions|"
     r"messages api|status code|http \d{3}|\b4\d\d\b|\bsse\b|logprobs|"
     r"response_format|tool_choice|sig-frontend|\bfrontend\b"),
    ("★ Parsers", 3, "start-here: tool / reasoning parsers, unit-testable "
     "without a GPU", r"tool[ _-]?(call|pars|choice)|function[ _-]?call|"
     r"reasoning|<think>|\bparsers?\b|chat template"),
    ("★ Python worker handlers", 2, "start-here: components/src edits need "
     "no rebuild", r"language::python|handler|chat processor|"
     r"backend::(vllm|sglang|trtllm)|worker"),
    ("★ Router plugins / mocker", 3, "start-here: policies are plugins; "
     "the mocker tests without a GPU",
     r"\bmocker\b|router polic|routing polic|plugin|selection ?service|"
     r"least[ _-]loaded|round[ _-]robin|sig-router|\brouter\b"),
    ("★ Docs / examples / recipes", 2, "start-here: most good first issues "
     "are here", r"\bdocs?\b|documentation|example|recipe|\bguide\b|"
     r"readme|helm|manifest"),
    ("KV routing / disaggregation", 3, "career focus: distributed serving",
     r"kv[ _-]?(aware|routing|indexer|memory|cache)|prefix|disagg|prefill|"
     r"\bnixl\b|kv[ _-]?transfer|hostpinned|offload"),
    ("Fault tolerance", 2, "career focus: migration, cancellation, "
     "recovery", r"fault[ _-]?toleran|migrat|cancel|abort|retry|recover|"
     r"drain|graceful|inhibit"),
    ("Observability", 3, "career focus: metrics, low blast radius",
     r"metric|prometheus|observab|tracing|opentelemetry|\botel\b|grafana|"
     r"dashboard|profil|nsight|benchmark|aiperf"),
    ("Rust", 1, "you know some Rust; most of Dynamo is Rust",
     r"language::rust"),
]
PENALTIES = [
    (-3, "🔒 wire contract / DEP area", r"preprocessedrequest|"
     r"llmengineoutput|wire (format|contract)|model[ _-]?card|\bmdc\b|"
     r"discovery|request[ _-]plane|event[ _-]plane|response[ _-]plane|"
     r"\bzmq\b|\bnats\b|\betcd\b|kv[ _-]?hash|block hash|backend[ _-]common"
     r"|\bcrd\b|conversion webhook"),
    (-1, "operator / k8s (needs a cluster)", r"operator|deployment::k8s|"
     r"\bdgd\b|dgdr|kubernetes|\bepp\b"),
    (-2, "kernel / GPU-memory work (later)", r"kernel|cutlass|\bptx\b|"
     r"cuda graph|\bgms\b|gpu memory service|fp8|nvfp4"),
    (-3, "other hardware", r"\bxpu\b|rocm|\bamd\b|\btpu\b|gaudi|neuron"),
    (-4, "not actionable", r"^\s*\[?(rfc|tracking|roadmap|dep\b|release|"
     r"ci\b|build:)|\bdep:|\bci\b|dependencies|^\s*build"),
    (-4, "someone already proposed doing it", r"^\s*\[contribution\]|"
     r"contribution-request|external-contribution"),
]
BONUS = [
    (1, "bug report", r"^\s*\[?bug"),
]

DYNAMO = dict(
    repo=REPO, name="Dynamo", state="state_dynamo.json", threshold=8,
    tracks=TRACKS, penalties=PENALTIES, bonus=BONUS,
    note="★ = start-here area from the Dynamo architecture map. Before "
         "starting: check no PR already references the issue, then comment to "
         "claim it. Anything touching a 🔒 area (wire contract, communication "
         "planes, model card, KV hashing, backend traits, operator API) needs "
         "a DEP first (docs/fern/pages/community/contributing/"
         "contribution-flow.mdx).")

_fetch_created = watch.fetch_new


def fetch_new(since, repo=REPO):
    """New issues, plus older ones newly labelled for newcomers."""
    found = {i["number"]: i for i in _fetch_created(since, repo)}
    ts = since.strftime("%Y-%m-%dT%H:%M:%SZ")
    for lab in HELP_LABELS:
        res = watch.gh("/search/issues", {
            "q": f'repo:{repo} is:issue is:open no:assignee label:"{lab}" '
                 f"updated:>={ts}", "per_page": 100})
        for i in res["items"]:
            found.setdefault(i["number"], i)
    return list(found.values())


if __name__ == "__main__":
    watch.fetch_new = fetch_new
    watch.main(DYNAMO)
