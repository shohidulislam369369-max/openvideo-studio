# OpenVideo Studio

Open-source, self-hostable AI video creation workspace. Current developer preview: **0.2.0**.

## What's implemented
- React + Vite video studio UI
- FastAPI backend with OpenAPI docs
- Provider adapter architecture
- Demo provider (workflow testing only; does not generate footage)
- **Replicate REST adapter** with asynchronous prediction polling
- SQLite persistence for jobs and scene storyboard entries
- Scene storyboard UI and API
- Media upload endpoint with MIME and size checks
- FFmpeg concat rendering endpoint for server-managed clips
- Docker Compose with persistent media volume

## Quick start
```bash
cp .env.example .env
# Optional: configure REPLICATE_API_TOKEN and REPLICATE_MODEL_VERSION
# The chosen Replicate model must support the configured input fields.
docker compose up --build
```
Open http://localhost:5173 and API docs at http://localhost:8000/docs.

## Live video generation via Replicate
1. Create a Replicate account and API token.
2. Choose a video model and copy its exact version identifier from the model's official API page.
3. Set `REPLICATE_API_TOKEN` and `REPLICATE_MODEL_VERSION` in the backend `.env`.
4. Check the model's input schema. Configure `REPLICATE_PROMPT_FIELD`, `REPLICATE_ASPECT_FIELD`, and `REPLICATE_DURATION_FIELD` to match. Some models use different fields or values; unsupported parameters must be adapted for that model.
5. Restart the backend. The Replicate option appears as configured in the UI.

The adapter uses Replicate's standard prediction creation and polling API. Generation charges are controlled by the provider; check model pricing before submitting. This starter does not yet calculate exact per-model costs or implement spend confirmation.

## FFmpeg rendering
The `/api/media/upload` endpoint stores allowed media in the managed media directory. The `/api/render` endpoint concatenates existing clips from that directory using FFmpeg. It expects compatible clips (matching codec, dimensions, frame rate, and audio layout). A production pipeline should normalize clips before concat and deliver files through authenticated, signed URLs.

## API
- `GET /api/health`
- `GET /api/providers`
- `POST /api/jobs` and `GET /api/jobs/{job_id}`
- `POST /api/projects/{project_id}/scenes` and `GET /api/projects/{project_id}/scenes`
- `POST /api/media/upload`
- `POST /api/render`

## Important production gaps
This is still a developer preview, not a secure public SaaS. Before opening registration to the public, add authentication/authorization, per-user encrypted BYOK vault, quotas and spend confirmation, Redis worker queue, webhook signature verification, upload scanning, private object storage with signed URLs, rate limits, abuse moderation, audit logs, and database migrations. SQLite and in-process polling are intended for small single-instance testing only.

## License
MIT.