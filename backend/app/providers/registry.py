from .demo import DemoProvider
from .replicate import ReplicateProvider

_PROVIDERS = {"demo": DemoProvider(), "replicate": ReplicateProvider()}

def get_provider(name: str):
    return _PROVIDERS.get(name)

def list_providers():
    return [{"id": p.name, "name": p.label, "configured": p.is_configured(),
             "mode": "demo" if p.name == "demo" else "live"} for p in _PROVIDERS.values()]
