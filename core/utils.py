# core/utils.py
import os, subprocess, datetime, json
from pathlib import Path

def ts():
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

def ensure_dirs(*paths):
    for p in paths:
        Path(p).mkdir(parents=True, exist_ok=True)

def run_cmd(cmd, cwd=None):
    started = datetime.datetime.now().isoformat()
    try:
        res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)
        ended = datetime.datetime.now().isoformat()
        return {
            "command": cmd,
            "returncode": res.returncode,
            "stdout": res.stdout,
            "stderr": res.stderr,
            "started": started,
            "ended": ended,
        }
    except FileNotFoundError as e:
        ended = datetime.datetime.now().isoformat()
        return {
            "command": cmd,
            "returncode": 127,
            "stdout": "",
            "stderr": f"FileNotFoundError: {e}",
            "started": started,
            "ended": ended,
        }
    except Exception as e:
        ended = datetime.datetime.now().isoformat()
        return {
            "command": cmd,
            "returncode": 1,
            "stdout": "",
            "stderr": str(e),
            "started": started,
            "ended": ended,
        }

def write_text(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path

def json_dump(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path

def load_config(path: Path):
    if path.exists():
        import yaml
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    # defaults
    return {
        "reports_dir": "reports",
        "logs_dir": "logs",
        "tool_paths": {},
        "wordlists": {},
        "defaults": {},
    }

def make_run_dir(base: Path):
    run_id = ts()
    run_dir = base / f"run_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_dir
