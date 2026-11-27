"""Generic ComfyUI API adapter for open-source video workflows."""
import json
import uuid
from urllib.parse import urlencode

import httpx

from .base import VideoProvider, ProviderResult
from ..schemas import JobCreate
from ..config import settings


class ComfyUIProvider(VideoProvider):
    name = "comfyui"
    label = "ComfyUI · Open-source (free runtime)"

    def is_configured(self) -> bool:
        return bool(settings.comfyui_base_url and settings.comfyui_workflow_json)

    async def submit(self, request: JobCreate) -> ProviderResult:
        if not self.is_configured():
            return ProviderResult(
                "failed",
                "ComfyUI is not connected. Configure COMFYUI_BASE_URL and COMFYUI_WORKFLOW_JSON on the backend.",
            )

        try:
            workflow = json.loads(settings.comfyui_workflow_json)
        except json.JSONDecodeError as exc:
            raise RuntimeError("COMFYUI_WORKFLOW_JSON must contain a valid ComfyUI API workflow JSON.") from exc

        node = workflow.get(str(settings.comfyui_prompt_node_id))
        if not isinstance(node, dict) or not isinstance(node.get("inputs"), dict):
            raise RuntimeError("Configured ComfyUI prompt node was not found in the API workflow.")

        node["inputs"][settings.comfyui_prompt_input] = request.prompt

        base = settings.comfyui_base_url.rstrip("/")
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{base}/prompt",
                json={"prompt": workflow, "client_id": str(uuid.uuid4())},
            )
            response.raise_for_status()
            data = response.json()

        prompt_id = data.get("prompt_id")
        if not prompt_id:
            raise RuntimeError("ComfyUI did not return a prompt_id.")
        return ProviderResult(
            "starting",
            "ComfyUI accepted the workflow. Video generation is processing on your configured GPU runtime.",
            prompt_id,
        )

    async def poll(self, prompt_id: str) -> dict:
        base = settings.comfyui_base_url.rstrip("/")
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(f"{base}/history/{prompt_id}")
            response.raise_for_status()
            history = response.json()

        item = history.get(prompt_id)
        if not item:
            return {"status": "processing"}

        outputs = item.get("outputs") or {}
        for node_outputs in outputs.values():
            for kind in ("videos", "gifs"):
                files = node_outputs.get(kind) or []
                if files:
                    media = files[0]
                    query = urlencode({
                        "filename": media.get("filename", ""),
                        "subfolder": media.get("subfolder", ""),
                        "type": media.get("type", "output"),
                    })
                    return {
                        "status": "succeeded",
                        "output_url": f"{base}/view?{query}",
                    }

        status = (item.get("status") or {}).get("status_str", "")
        if status == "error":
            return {"status": "failed", "error": "ComfyUI workflow failed. Check the ComfyUI console."}
        if status == "success":
            return {"status": "succeeded", "output_url": None}
        return {"status": "processing"}
