from uuid import uuid4
from pathlib import Path
import asyncio
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .schemas import JobCreate, JobResponse, SceneCreate, RenderRequest
from .providers.registry import get_provider, list_providers
from .storage import init_db, save_job, get_job, save_scene, list_scenes
from .render import render_concat, RenderError

app = FastAPI(title=settings.app_name, version="0.3.0", description="Free-first, open-source video studio with a ComfyUI workflow adapter.")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=False,
                   allow_methods=["GET","POST"], allow_headers=["Content-Type"])

@app.on_event("startup")
async def startup():
    init_db()
    Path(settings.media_dir).mkdir(parents=True, exist_ok=True)


def extract_output(data: dict, provider_name: str):
    if provider_name == "comfyui":
        return data.get("output_url")
    output = data.get("output")
    if isinstance(output, list) and output:
        return output[-1]
    if isinstance(output, str):
        return output
    return None


async def monitor_provider(job_id: str, provider_name: str, provider_job_ref: str):
    provider = get_provider(provider_name)
    for _ in range(360):
        await asyncio.sleep(5)
        try:
            data = await provider.poll(provider_job_ref)
        except Exception as exc:
            job = get_job(job_id) or {}
            job.update(status="failed", message=f"Provider polling failed: {type(exc).__name__}")
            save_job(job)
            return

        status = data.get("status", "processing")
        job = get_job(job_id) or {}
        if status == "succeeded":
            job.update(status="succeeded", message="Generation completed.", output_url=extract_output(data, provider_name))
            save_job(job)
            return
        if status in ("failed", "canceled", "error"):
            job.update(status="failed" if status == "error" else status, message=data.get("error") or "Provider workflow failed.")
            save_job(job)
            return
        job.update(status=status, message="Video generation is processing.")
        save_job(job)

    job = get_job(job_id) or {}
    job.update(status="timeout", message="Generation is still running. Check the connected GPU runtime.")
    save_job(job)


@app.get("/api/health")
async def health():
    return {"status": "ok", "app": settings.app_name, "version": "0.3.0", "free_mode": True}


@app.get("/api/providers")
async def providers():
    return {"providers": list_providers()}


@app.post("/api/jobs", response_model=JobResponse)
async def create_job(request: JobCreate):
    provider = get_provider(request.provider)
    if provider is None:
        raise HTTPException(400, "Unknown provider. Check /api/providers.")
    if not provider.is_configured():
        raise HTTPException(409, "This free engine is not connected yet. Configure its backend runtime first.")
    try:
        result = await provider.submit(request)
    except Exception as exc:
        raise HTTPException(502, f"Provider request failed: {str(exc)[:300]}")

    job_id = str(uuid4())
    job = {
        "id": job_id,
        "status": result.status,
        "provider": provider.name,
        "message": result.message,
        "output_url": None,
        "provider_job_ref": result.output_url,
        "prompt": request.prompt,
        "aspect_ratio": request.aspect_ratio,
        "duration_seconds": request.duration_seconds,
        "style": request.style,
    }
    save_job(job)
    if result.output_url and hasattr(provider, "poll"):
        asyncio.create_task(monitor_provider(job_id, provider.name, result.output_url))
    return JobResponse(**{k: job[k] for k in ("id", "status", "provider", "message", "output_url")})


@app.get("/api/jobs/{job_id}", response_model=JobResponse)
async def read_job(job_id: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found.")
    return JobResponse(**{k: job.get(k) for k in ("id", "status", "provider", "message", "output_url")})


@app.post("/api/projects/{project_id}/scenes")
async def add_scene(project_id: str, request: SceneCreate):
    scene = {"id": str(uuid4()), "project_id": project_id, **request.model_dump()}
    save_scene(scene)
    return scene


@app.get("/api/projects/{project_id}/scenes")
async def scenes(project_id: str):
    return {"scenes": list_scenes(project_id)}


@app.post("/api/media/upload")
async def upload_media(file: UploadFile = File(...)):
    allowed = {"video/mp4", "video/quicktime", "video/webm", "image/jpeg", "image/png", "image/webp", "audio/mpeg", "audio/wav"}
    if file.content_type not in allowed:
        raise HTTPException(415, "Unsupported media type.")
    data = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, "Upload exceeds configured limit.")
    ext = Path(file.filename or "upload.bin").suffix[:10]
    target = Path(settings.media_dir).resolve()
    target.mkdir(parents=True, exist_ok=True)
    name = f"{uuid4().hex}{ext}"
    dest = target / name
    dest.write_bytes(data)
    return {"file_name": name, "media_path": str(dest), "content_type": file.content_type, "size_bytes": len(data)}


@app.post("/api/render")
async def render(request: RenderRequest):
    try:
        output = await asyncio.to_thread(render_concat, request.clips, request.output_name)
    except RenderError as exc:
        raise HTTPException(400, str(exc))
    except FileNotFoundError:
        raise HTTPException(500, "FFmpeg binary not found. Install FFmpeg or configure FFMPEG_BINARY.")
    return {"status": "completed", "output_path": output, "message": "Render completed. Configure private media delivery before public deployment."}
