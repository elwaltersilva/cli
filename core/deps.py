# core/deps.py
from pathlib import Path
import shutil
from rich.console import Console
from rich.table import Table
from rich import box

console = Console()

def check_dependencies(cfg: dict):
    tools = cfg.get("tool_paths", {})
    table = Table(title="Dependencias", box=box.SIMPLE_HEAVY)
    table.add_column("Herramienta")
    table.add_column("Ruta")
    for name, binname in tools.items():
        path = shutil.which(binname)
        table.add_row(name, path or "[red]NO ENCONTRADO[/red]")
    console.print(table)
    missing = [k for k,v in tools.items() if not shutil.which(v)]
    if missing:
        console.print(f"[red]Faltan[/red]: {', '.join(missing)}")
    else:
        console.print("[green]Todo OK[/green]")
