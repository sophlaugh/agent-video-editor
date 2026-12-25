# Agent Video Editor | LoveDataScience

Our Christmas concept video is a simulation of the intended multi-agent editing experience. This initial implementation uses real deterministic processing workers, not autonomous LLM agents.

## Quick start

Install Python 3.10+ and FFmpeg (including ffprobe and libx264). Then:

```sh
git clone https://github.com/sophlaugh/agent-video-editor.git
cd agent-video-editor
python app.py
```

Open http://127.0.0.1:8765. Choose an MP4 (up to 100 MiB), start time, duration (up to 120 seconds), and saturation. Render and download the result. Original audio is retained where present, re-encoded as AAC. Worker indicators respond to actual backend events. The displayed processing blocks are not yet a full nonlinear timeline.

Local trusted use only. No authentication, resource isolation, or production security hardening. Stop the server to clear temporary files. Do not expose to the network. Automated tests cover rendering, event storage and the timeline, and run on every change.

## Roadmap

- Extend the automated tests to event delivery in the browser.
- Add shared timeline, real progress and event-driven cursor trails.
- Add captions, motion graphics, audio analysis and human approval.
- Add model-backed planning and independent agent execution.
- Evaluate reusable open-source editing and orchestration libraries and their licenses.

Released under the [MIT License](LICENSE).
