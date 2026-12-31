"""Safe reading and writing of JSON."""
import json
import os
import time


def read_text(path):
    """The file may be busy for a moment (antivirus, backup): try several times."""
    for _ in range(10):
        try:
            return path.read_text(encoding="utf-8-sig")
        except PermissionError:
            time.sleep(0.1)
    return path.read_text(encoding="utf-8-sig")


def load_json(path, default):
    try:
        return json.loads(read_text(path))
    except FileNotFoundError:
        return default
    except (OSError, ValueError):
        # never overwrite a damaged file: put it aside
        try:
            os.replace(path, path.with_suffix(".broken"))
        except OSError:
            pass
        return default


def save_json(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temp, path)      # an interrupted write does not damage the file
