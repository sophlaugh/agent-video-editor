# Acceptance register — 2026-12-10

Baseline main CI: [run 10](https://github.com/sophlaugh/agent-video-editor/actions/runs/48593324342), successful at 8396ef35149b3120f86c5cc45563e485d81390b8.

| Criterion | Status / evidence |
|---|---|
| MP4 rendering and audio retention | Baseline integration tests pass |
| Versioned commands and deterministic workers | Baseline tests pass; single source only |
| SQLite events and final snapshot | Baseline tests pass |
| Persistent media recovery | Review branch e76e68cecad81e2c89c9d6f72c53cd7188d13802; project listing dc6e460532ebd8a7f5a17def0b7bae3aa443ed37; HTTP recovery test 6bdf99d9598d485efd720e1a9541efa7d8f05b8a; backend CI passed run 15; browser recovery commit 568b933 passed [run 16](https://github.com/sophlaugh/agent-video-editor/actions/runs/48616278969); browser E2E still pending |
| Editable multitrack, undo/redo, human approval | Pure state model 6aa89bb; tests 1174b17; [run 19](https://github.com/sophlaugh/agent-video-editor/actions/runs/48629750990) passed; persistence 3fe263d, HTTP 08a70f4, regression test 5d91300 committed; new CI pending; UI and rendering integration pending |
| Model-backed agents, explicit provider | Pending |
| Live cursors/trails | Basic event indicators only |
| Captions, motion graphics, advanced audio/color | Pending; saturation only |
| OpenTimelineIO | Pending |
| Browser E2E | Pending |
| Security and resource limits | Partial; disk quota, job concurrency, request validation and interrupted job recovery outstanding |
| Reproducible install and docs | Partial |
| Christmas footage acceptance | Source unavailable in this run |
| Distribution license | Owner selection pending |

Recovery currently exposes saved source/export and metadata via HTTP; browser recovery UI implemented; browser E2E and interrupted render handling remain outstanding. No upstream source copied. No public deployment.

## AVE-017/018 evidence — 2026-12-10

- Browser editorial controls: c597a54; [run 25](https://github.com/sophlaugh/agent-video-editor/actions/runs/48662202470) previously reported successful; browser E2E not established.
- Renderer command generator: 3f9c7bedba81d5781e6c3a93796f63835d397b61; [run 26](https://github.com/sophlaugh/agent-video-editor/actions/runs/48698190968) confirmed successful, but lacked dedicated renderer execution coverage.
- Dedicated synthetic FFmpeg regression: cce67d9cac98db0173c7de1deb7fe16ed116d12f; checks clip positioning, black gaps, audio stream presence, duration and resource limit. CI status at recording: [{"id":48728548706,"status":"in_progress","conclusion":null}]. No local execution claimed.
- Remaining: approved revision export integration, silent-source handling, independent assets, audio content verification, render concurrency, actual Christmas footage. Synthetic fixture is not Christmas acceptance.
