import importlib.util
from pathlib import Path
import sys
import types

PACKAGE = "custom_components.eau_veolia"
ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "eau_veolia"

# Load the API without the integration's __init__, which needs Home Assistant.
for name, path in (("custom_components", ROOT.parent), (PACKAGE, ROOT)):
    module = types.ModuleType(name)
    module.__path__ = [str(path)]
    sys.modules.setdefault(name, module)

for name in ("const", "api"):
    spec = importlib.util.spec_from_file_location(f"{PACKAGE}.{name}", ROOT / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
