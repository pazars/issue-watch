"""Find new sgl-project/sglang issues that suit Davis's contribution plan.

Same engine as watch.py (vLLM); only the scoring config differs. Run by
.github/workflows/sglang.yml every 30 minutes.

Tracks come from the SGLang architecture map: the ★ start-here areas (where
newcomers land most commits and the repo has guides) and the career focus
areas as stretch goals. Scheduler, TokenizerManager and ModelRunner are 🔒 on
the map: their files are orchestration-only, so issues there are flagged.

Local dry run on an exported list:  python sglang_watch.py --dry-run issues.json
"""

import watch

TRACKS = [
    ("★ Parsers", 3, "start-here area: detector classes, tests need no GPU",
     r"tool[ _-]?(call|pars|choice)|function[ _-]?call|reasoning[ _-]?pars"
     r"|reasoning_(content|tokens)|<think>|\bparser\b|detector|harmony"),
    ("★ OpenAI API", 3, "start-here area: spec defines the expected behaviour",
     r"openai|chat/completions|/v1/|responses api|\bresponses\b|completions"
     r" api|/v1/messages|anthropic|api[ _-]server|http_server|protocol|"
     r"pydantic|status code|http \d{3}|\bsse\b|logprobs|response_format|"
     r"tool_choice"),
    ("★ Multimodal processors", 2, "start-here area: one processor per model "
     "family", r"multi-modal|multimodal|\bvlm\b|image|video input|audio input"
     r"|mm[ _-]?processor"),
    ("★ Structured output", 3, "start-here area: grammar backends behind one "
     "interface", r"xgrammar|grammar|json[ _-]?schema|structured output|"
     r"constrained|\bregex\b|ebnf"),
    ("★ HiCache storage", 3, "start-here area: pluggable L3 backends",
     r"hicache|hierarchical cache|\bl3\b|storage backend|hf3fs|mooncake store"),
    ("★ Model loading", 2, "start-here area: weight formats and updates",
     r"weight load|load(ing)? weights|model_loader|safetensors|\bgguf\b|"
     r"update_weights|weight update"),
    ("★ Rust frontend", 2, "start-here area: parity gaps, separate crates",
     r"\brust\b|sglang-server|sglang-processor|rust-renderer|rust-processor|"
     r"\bgrpc\b"),
    ("★ Models / quantization", 1, "start-here area, needs a GPU",
     r"new-model|new model|model support|support .{1,40} model|\bquant"),
    ("Scheduler / KV cache", 3, "stretch, career focus; scheduler.py is 🔒 "
     "orchestration-only, logic goes in scheduler_components/",
     r"schedul|preempt|retract|radix|prefix[ _-]?cach|memory-pool|"
     r"kv[ _-]?(cache|pool)[ _-]?(manag|alloc|evict|usage|siz)|"
     r"chunked[ _-]?prefill|priority|max_running|\bevict"),
    ("Disaggregation / KV transfer", 3, "stretch, career focus: "
     "distributed serving",
     r"disaggregat|\bp/d\b|\bpd\b|kv[ _-]?transfer|nixl|mooncake|\bmori\b|"
     r"bootstrap|\bepd\b"),
    ("Observability", 3, "career focus: metrics and profiling, low blast "
     "radius", r"metric|prometheus|profil|tracing|opentelemetry|\botel\b|"
     r"observab"),
    ("Spec decode", 1, "career focus",
     r"specul|eagle|\bmtp\b|draft|dflash|dspark|ngram"),
]
PENALTIES = [
    (-2, "kernel work (later)", r"kernel|cutlass|\bptx\b|triton|deepgemm|"
     r"flashinfer|flash[ _-]?att|nvfp4|mxfp4|illegal memory|\bxid\b|"
     r"\bsm\d{2,3}\b|\bima\b"),
    (-3, "other hardware", r"rocm|\bamd\b|aiter|\bxpu\b|\bnpu\b|ascend|"
     r"\bmusa\b|mthreads|\bmlu\b|cambricon|\bhpu\b|intel|\bcpu\b|apple|"
     r"\bmps\b|\bmlx\b|arm64|\bppu\b|gfx\d|\bmi\d{3}"),
    (-3, "not actionable", r"^\s*\[(rfc|tracking|roadmap|release|ci|doc|docs|"
     r"misc|discussion)\]|\broadmap\b"),
    (-3, "diffusion runtime (not on the map)", r"diffusion|multimodal_gen|"
     r"\bwan\d|\bflux\b|ltx"),
    (-1, "question", r"^\s*\[(usage|question)\]"),
    (-3, "reporter is fixing it", r"^\s*\[(bugfix|fix)\]"),
    (-1, "🔒 frozen / orchestration file", r"model_runner\.py|scheduler\.py|"
     r"tokenizer_manager\.py"),
]
BONUS = [
    (1, "bug report", r"^\s*\[bug"),
    (2, "maintainers want help", r"good first issue|help wanted|"
     r"good second issue"),
]

SGLANG = dict(
    repo="sgl-project/sglang", name="SGLang", state="state_sglang.json",
    threshold=4, tracks=TRACKS, penalties=PENALTIES, bonus=BONUS,
    note="★ = start-here area and 🔒 = orchestration-only file, both from the "
         "SGLang architecture map. Before starting: check no PR already "
         "references the issue, then comment to claim it. Code style: "
         "docs/docs/developer_guide/contribution_guide.mdx.")

if __name__ == "__main__":
    watch.main(SGLANG)
