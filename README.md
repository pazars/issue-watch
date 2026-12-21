# Issue watch

Watches open-source repos for new issues that fit my contribution plan.
Currently: vLLM (`watch.py`, workflow "vLLM issue watch"), SGLang
(`sglang_watch.py`, workflow "SGLang issue watch") and Dynamo
(`dynamo_watch.py`, workflow "Dynamo issue watch").
Each project has its own config and state file; `watch.py` holds the shared
engine.

## vLLM
Every 30 minutes a GitHub Action looks at new open, unassigned issues in
vllm-project/vllm and scores their title and labels against my contribution
plan:

- the ★ start-here areas from my architecture map: tool/reasoning parsers,
  OpenAI API compatibility, the Rust frontend
- my career focus areas, as stretch goals: scheduler/KV cache, disaggregation
  and KV transfer, observability, spec decode

Kernel work and other hardware (ROCm, XPU, TPU) score lower. So do RFCs,
docs and CI issues, and issues whose reporter is already fixing them.

Matches are posted as an issue in this repo that @-mentions me, so GitHub
emails me and pushes to the GitHub mobile app.

- Tune: edit `TRACKS`, `PENALTIES` or `THRESHOLD` in `watch.py`.
- Preview: `python watch.py --dry-run issues.json`, where the file comes from
  `gh issue list --json number,title,labels,body`.
- Pause: Actions → vLLM issue watch → ⋯ → Disable workflow.

## SGLang
Every 30 minutes (at :15 and :45, offset from vLLM) the same engine scans new
open, unassigned issues in sgl-project/sglang. Tracks come from the SGLang
architecture map:

- the ★ start-here areas: tool/reasoning parsers, OpenAI API, multimodal
  processors, structured output, HiCache storage backends, model loading,
  the Rust frontend, models and quantization
- the career focus areas, as stretch goals: scheduler/KV cache, P/D
  disaggregation and KV transfer, observability, spec decode

Kernel work, other hardware (ROCm/AMD, NPU, XPU, MUSA, MLU, CPU, MLX), the
diffusion runtime, RFCs/roadmaps and issues whose reporter is fixing them
score lower. Issues that name a 🔒 orchestration-only file (scheduler.py,
tokenizer_manager.py, model_runner.py) lose a point.

- Tune: edit `TRACKS`, `PENALTIES` or `threshold` in `sglang_watch.py`.
- Preview: `python sglang_watch.py --dry-run issues.json`.
- Pause: Actions → SGLang issue watch → ⋯ → Disable workflow.

## Dynamo
Every 30 minutes (at :07 and :37) the same engine scans new open, unassigned
issues in ai-dynamo/dynamo, plus older ones newly labelled `good first issue`
or `help wanted` (those always notify). Tracks come from the Dynamo
architecture map and the career plan:

- the ★ start-here areas: per-API conversions (OpenAI / Anthropic /
  Responses), tool and reasoning parsers, Python worker handlers, router
  plugins and the mocker, docs / examples / recipes
- the career focus areas: KV routing and disaggregation, fault tolerance,
  observability

The map's 🔒 areas, which need a DEP (wire contract, request / event planes,
model card and discovery, KV hashing, backend traits, operator API), score
lower. So do Kubernetes-only work, kernels / GMS, other hardware, DEPs, CI and
build issues, and `[CONTRIBUTION]` issues, where someone has already proposed
doing the work. A score of 8 or more notifies: about 2 a day on December 2026
traffic.

- Tune: edit `TRACKS`, `PENALTIES` or `threshold` in `dynamo_watch.py`.
- Preview: `python dynamo_watch.py --dry-run issues.json` (see its docstring).
- Pause: Actions → Dynamo issue watch → ⋯ → Disable workflow.
