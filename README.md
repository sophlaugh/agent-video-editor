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

Local trusted use only. No authentication, resource isolation, or production security hardening. Source media, exports and SQLite records persist under AVE_DATA_DIR (default ~/.agent-video-editor). Stop the server before manually removing that directory; removal deletes saved projects. Do not expose to the network. Initial implementation pending end-to-end testing.

## Roadmap

- Validate rendering and event delivery with automated tests.
- Add shared timeline, real progress and event-driven cursor trails.
- Add captions, motion graphics, audio analysis and human approval.
- Add model-backed planning and independent agent execution.
- Evaluate reusable open-source editing and orchestration libraries and their licenses.

Source availability does not yet imply a granted open-source license; license selection is pending.

Editorial API: GET /editorial/{job}; POST JSON with action (propose, approve, reject, undo, redo), expected revision and tracks for propose. Editorial changes do not yet affect exports.
