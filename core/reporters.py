# core/reporters.py
from pathlib import Path
import json, re

from .utils import write_text, json_dump

def _collect(run_dir: Path):
    metas = []
    for j in sorted(run_dir.glob("*.json")):
        try:
            metas.append(json.loads(j.read_text(encoding="utf-8")))
        except Exception:
            pass
    return metas

def _head_text(path: Path, max_lines=30):
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        return "\n".join(lines[:max_lines])
    except Exception:
        return ""

def aggregate_summary(run_dir: Path):
    metas = _collect(run_dir)
    # JSON summary
    summary = {
        "run_dir": str(run_dir.name),
        "tools": [],
    }
    md_lines = [f"# Summary — {run_dir.name}", ""]
    for m in metas:
        tool = m.get("tool", "unknown")
        out_txt = m.get("output_txt")
        rc = m.get("returncode")
        cmd = " ".join(m.get("command", []))
        summary["tools"].append({
            "tool": tool,
            "returncode": rc,
            "output_txt": out_txt,
            "command": cmd,
            "started": m.get("started"),
            "ended": m.get("ended"),
        })
        md_lines.append(f"## {tool}")
        md_lines.append(f"- returncode: `{rc}`")
        md_lines.append(f"- command: `{cmd}`")
        if out_txt:
            md_lines.append(f"- output: `{out_txt}`")
            md_lines.append("```")
            md_lines.append(_head_text(run_dir / out_txt))
            md_lines.append("```")
        md_lines.append("")
    json_dump(run_dir / "summary.json", summary)
    write_text(run_dir / "summary.md", "\n".join(md_lines))
    return run_dir / "summary.md"
