# OpenVideo Studio

Open-source, self-hostable AI video creation workspace. Current developer preview: **0.3.0**.

## Free-first AI engine

The Free edition intentionally does not call paid video APIs. It includes a ComfyUI adapter for open-source video workflows (for example, a Wan-family workflow supported by the ComfyUI installation you connect).

**Important:** ComfyUI is the free/open-source engine, not a free hosted GPU service. You need a GPU runtime you own or can access. A free Colab session may work when GPU availability permits, but sessions can disconnect and quotas/availability can change. There is no promise of unlimited free cloud generation.

### Connect ComfyUI

1. Run ComfyUI on a GPU machine or a temporary notebook runtime.
2. Load a video workflow and export it using **Save (API Format)**. The exported JSON must be the API-format prompt graph, not the normal UI workflow.
3. Make the ComfyUI server reachable from the Render backend using a secure HTTPS tunnel. Do not expose an unauthenticated ComfyUI server directly to the public internet.
4. Set these backend environment variables:
   - `COMFYUI_BASE_URL`: the HTTPS base URL of your ComfyUI server/tunnel.
   - `COMFYUI_WORKFLOW_JSON`: the complete API-format workflow JSON as one environment variable.
   - `COMFYUI_PROMPT_NODE_ID`: node ID whose input receives the text prompt (default `6`).
   - `COMFYUI_PROMPT_INPUT`: prompt input name on that node (default `text`; many CLIPTextEncode workflows use `text`).
5. Ensure the workflow has a video output node that writes to ComfyUI history as a `videos` or `gifs` output. The adapter polls history and returns the ComfyUI view URL.

The adapter currently injects the user's prompt into one configured node. It does not automatically rewrite duration, aspect ratio, seed, or model settings; configure those in the saved workflow itself.

## What's implemented
- React + Vite video studio UI
- FastAPI backend with OpenAPI docs
- Free-first provider registry (ComfyUI + workflow-only Demo)
- Generic ComfyUI API adapter with prompt submission and history polling
- SQLite persistence for jobs and scene storyboard entries
- Media upload endpoint with MIME and size checks
- FFmpeg concat rendering endpoint for server-managed clips

## Quick start
```bash
cp .env.example .env
docker compose up --build
```

## API
- `GET /api/health`
- `GET /api/providers`
- `POST /api/jobs` and `GET /api/jobs/{job_id}`
- `POST /api/projects/{project_id}/scenes` and `GET /api/projects/{project_id}/scenes`
- `POST /api/media/upload`
- `POST /api/render`

## Important limitations
This is still a developer preview, not a secure public SaaS. ComfyUI must be connected to a reachable GPU runtime before generation can work. Free notebook GPU access is not guaranteed or permanent. Before public launch, add authentication, per-user isolation, a durable worker queue, secure private media storage, rate limits, moderation, and persistent database migrations.

## License
MIT.
