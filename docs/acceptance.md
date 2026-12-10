# Acceptance register — 2026-12-10

Baseline main CI: [run 10](https://github.com/sophlaugh/agent-video-editor/actions/runs/48593324342), successful at 8396ef35149b3120f86c5cc45563e485d81390b8.

| Criterion | Status / evidence |
|---|---|
| MP4 rendering and audio retention | Baseline integration tests pass |
| Versioned commands and deterministic workers | Baseline tests pass; single source only |
| SQLite events and final snapshot | Baseline tests pass |
| Persistent media recovery | Review branch e76e68cecad81e2c89c9d6f72c53cd7188d13802; project listing dc6e460532ebd8a7f5a17def0b7bae3aa443ed37; HTTP recovery test 6bdf99d9598d485efd720e1a9541efa7d8f05b8a; CI pending |
| Editable multitrack, undo/redo, human approval | Pending |
| Model-backed agents, explicit provider | Pending |
| Live cursors/trails | Basic event indicators only |
| Captions, motion graphics, advanced audio/color | Pending; saturation only |
| OpenTimelineIO | Pending |
| Browser E2E | Pending |
| Security and resource limits | Partial; disk quota, job concurrency, request validation and interrupted job recovery outstanding |
| Reproducible install and docs | Partial |
| Christmas footage acceptance | Source unavailable in this run |
| Distribution license | Owner selection pending |

Recovery currently exposes saved source/export and metadata via HTTP; browser recovery UI and interrupted render handling remain outstanding. No upstream source copied. No public deployment.
