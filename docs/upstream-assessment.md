# AVE-005/006 — Upstream assessment

Date: 2026-12-10

| Upstream | Evaluation fork | License evidence | Decision |
|---|---|---|---|
| AcademySoftwareFoundation/OpenTimelineIO | sophlaugh/OpenTimelineIO | LICENSE.txt: Apache-2.0 | Candidate official Python dependency; verify released version and notices before distribution |
| hyperdrift-io/hyper-video-mesh | sophlaugh/hyper-video-mesh | LICENSE not found; package.json has no license field | Architecture research only; no source incorporation until permission verified |
| 0xsline/OpenChatCut | sophlaugh/OpenChatCut | LICENSE: AGPL v3; package.json: AGPL-3.0-or-later | Independent evaluation; no source incorporation without license compatibility assessment |

Reviewed README and license evidence from evaluation forks. Also reviewed HyperVideoMesh AGENTS.md and package manifest, and OpenChatCut package manifest. This is not a full source or transitive dependency audit. No upstream code has been copied.

Architecture: original Python command validation and versioned shared state, deterministic workers initially, explicit human approval, FFmpeg rendering, optional future OTIO interchange adapter. SQLite persistence and independent model adapters are planned, not implemented. UI activity must derive from real execution events. Keep evaluation forks unmodified.

The original project's license is pending owner selection. Public visibility alone is not an open-source license.
