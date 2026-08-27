from pathlib import Path
import json

def load_json(path, default=None):
    path = Path(path)
    if not path.exists():
        return default if default is not None else []
    return json.loads(path.read_text(encoding="utf-8"))

def save_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")
