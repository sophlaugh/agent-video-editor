# Agent Video Editor — upstream integration
This branch preserves the Python prototype but uses OpenChatCut as a separate, pinned local editor process. Upstream source is fetched directly, not copied or relicensed. OpenChatCut is AGPL-3.0-or-later; retain its license, notices and corresponding-source obligations when distributing it or modifications. HyperVideoMesh remains reference-only (reuse permission unverified).
## Launch
Install Git, Python 3.10+ and Node >=24.22.1,<25. Review bootstrap.py and the pinned upstream package scripts before installation. Run from the repository root:
```sh
python integration/bootstrap.py
```
Open http://localhost:5199. The editor runs on the same machine. No provider is configured automatically; enable a locally installed Codex CLI or another explicitly authorized provider in editor settings. Keep media and credentials local unless you explicitly authorize a provider.
Pinned source: https://github.com/sophlaugh/OpenChatCut/tree/1d555c2b0684fd765a97652e5ce59989cb8cfed2
## Integration boundaries
The upstream editor supports external MCP draft sessions and manual approval at http://localhost:5199/api/external-mcp/mcp. This is the preferred collaboration boundary. The bootstrap is not itself a multi-agent system. Installation, actual export, simultaneous model-backed agents and event visualization remain unverified.
## Independent review
Review pinned upstream source, bootstrap, dependency lock and original prototype separately. Run the actual editor and verify import, preview, draft approval, export and restart before marking acceptance. No public deployment or paid API activation is authorized.
