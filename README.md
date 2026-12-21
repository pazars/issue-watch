# Issue watch

Watches open-source repos for new issues that fit my contribution plan.
Currently: vLLM (`watch.py`, workflow "vLLM issue watch"). SGLang and Dynamo
are being added.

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
