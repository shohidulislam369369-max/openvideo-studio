from .demo import DemoProvider
from .comfyui import ComfyUIProvider

# Paid providers are intentionally excluded from the Free edition.
_PROVIDERS = {
    "comfyui": ComfyUIProvider(),
    "demo": DemoProvider(),
}

def get_provider(name: str):
    return _PROVIDERS.get(name)

def list_providers():
    return [
        {
            "id": p.name,
            "name": p.label,
            "configured": p.is_configured(),
            "mode": "open-source" if p.name == "comfyui" else "demo",
        }
        for p in _PROVIDERS.values()
    ]
