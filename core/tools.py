# core/tools.py
from pathlib import Path
import shutil
from .utils import run_cmd, write_text, json_dump, ts
from rich.console import Console

console = Console()

def _save_result(run_dir: Path, tool: str, result: dict, preferred_name=""):
    name = preferred_name or f"{tool}_{ts()}"
    out_txt = run_dir / f"{name}.txt"
    meta_json = run_dir / f"{name}.json"
    # merge stdout+stderr to txt (still keep meta json)
    content = (result.get("stdout","") or "") + "\n" + (result.get("stderr","") or "")
    write_text(out_txt, content)
    json_dump(meta_json, {
        "tool": tool,
        **result,
        "output_txt": str(out_txt.name),
    })
    console.print(f"[green]Guardado[/green]: {out_txt.name}")
    return out_txt, meta_json

def _bin(cfg, key):
    return cfg.get("tool_paths", {}).get(key, key)

def tools_nmap_vuln(cfg, target: str, run_dir: Path):
    binname = _bin(cfg, "nmap")
    cmd = [binname, "-sV", "--script", "vuln", target]
    res = run_cmd(cmd)
    return _save_result(run_dir, "nmap_vuln", res, preferred_name=f"nmap_vuln_{target.replace('/','_')}")

def tools_sherlock(cfg, username: str, site: str, run_dir: Path):
    binname = _bin(cfg, "sherlock")
    cmd = [binname, username]
    if site: cmd.extend(["--site", site])
    res = run_cmd(cmd)
    return _save_result(run_dir, "sherlock", res, preferred_name=f"sherlock_{username}")

def tools_wafw00f(cfg, url: str, run_dir: Path):
    binname = _bin(cfg, "wafw00f")
    cmd = [binname, "-a", "-v", url]
    res = run_cmd(cmd)
    return _save_result(run_dir, "wafw00f", res, preferred_name=f"wafw00f_{url.replace('/','_')}")

def tools_nikto(cfg, target: str, run_dir: Path):
    binname = _bin(cfg, "nikto")
    out_name = f"nikto_{target.replace('/','_')}"
    out_path = run_dir / f"{out_name}.txt"
    cmd = [binname, "-host", target, "-output", str(out_path)]
    res = run_cmd(cmd)
    # nikto escribe a archivo propio; igual guardamos stdout/stderr
    _save_result(run_dir, "nikto_stdout", res, preferred_name=f"{out_name}_stdout_stderr")
    return out_path

def tools_whatweb(cfg, url: str, run_dir: Path):
    binname = _bin(cfg, "whatweb")
    out_name = f"whatweb_{url.replace('/','_')}"
    out_path = run_dir / f"{out_name}.txt"
    cmd = [binname, url, f"--log-brief={out_path}"]
    res = run_cmd(cmd)
    _save_result(run_dir, "whatweb_stdout", res, preferred_name=f"{out_name}_stdout_stderr")
    return out_path

def tools_dirbuster(cfg, run_dir: Path):
    jar = cfg.get("dirbuster_jar", "")
    if jar:
        cmd = ["java", "-jar", jar]
    else:
        binname = _bin(cfg, "dirbuster")
        cmd = [binname]
    res = run_cmd(cmd)
    return _save_result(run_dir, "dirbuster", res)

def tools_curl(cfg, url: str, head: bool, run_dir: Path):
    binname = _bin(cfg, "curl")
    cmd = [binname, "-I" if head else "-sS", url]
    res = run_cmd(cmd)
    return _save_result(run_dir, "curl", res, preferred_name=f"curl_{url.replace('/','_')}")

def tools_gobuster_dir(cfg, url: str, wordlist: str, run_dir: Path):
    binname = _bin(cfg, "gobuster")
    out_name = f"gobuster_dir_{url.replace('/','_')}"
    out_path = run_dir / f"{out_name}.txt"
    cmd = [binname, "dir", "-u", url, "-w", wordlist, "-o", str(out_path)]
    res = run_cmd(cmd)
    _save_result(run_dir, "gobuster_stdout", res, preferred_name=f"{out_name}_stdout_stderr")
    return out_path

def tools_dirsearch(cfg, url: str, wordlist: str, run_dir: Path):
    binname = _bin(cfg, "dirsearch")
    out_name = f"dirsearch_{url.replace('/','_')}"
    out_path = run_dir / f"{out_name}.txt"
    cmd = [binname, "-u", url, "-w", wordlist, "-e", "*", "-o", str(out_path)]
    res = run_cmd(cmd)
    _save_result(run_dir, "dirsearch_stdout", res, preferred_name=f"{out_name}_stdout_stderr")
    return out_path

def tools_wfuzz(cfg, url_with_fuzz: str, wordlist: str, run_dir: Path):
    binname = _bin(cfg, "wfuzz")
    out_name = f"wfuzz_{url_with_fuzz.replace('/','_')}"
    out_path = run_dir / f"{out_name}.txt"
    cmd = [binname, "-c", "-z", f"file,{wordlist}", url_with_fuzz]
    res = run_cmd(cmd)
    _save_result(run_dir, "wfuzz_stdout", res, preferred_name=f"{out_name}_stdout_stderr")
    return out_path

def tools_nuclei(cfg, url: str, templates: str, run_dir: Path):
    binname = _bin(cfg, "nuclei")
    out_name = f"nuclei_{url.replace('/','_')}"
    out_path = run_dir / f"{out_name}.txt"
    cmd = [binname, "-u", url, "-t", templates, "-o", str(out_path)]
    res = run_cmd(cmd)
    _save_result(run_dir, "nuclei_stdout", res, preferred_name=f"{out_name}_stdout_stderr")
    return out_path
