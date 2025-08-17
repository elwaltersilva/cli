#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys, datetime, json, time, shutil
from pathlib import Path
import yaml
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich import box

from core.utils import ts, ensure_dirs, run_cmd, write_text, json_dump, load_config, make_run_dir
from core.deps import check_dependencies
from core.tools import *
from core.reporters import aggregate_summary

console = Console()
BANNER = r"""   ______ _ _    __        __      _ _           _ _ _           
  / ____/(_) |   \ \      / /     | | |         | | (_)          
 | |     _ _| |_   \ \ /\ / /_ __ | | | __ _  __| | |_ _ __  ___ 
 | |    | | | __|   \ V  V /| '_ \| | |/ _` |/ _` | | | '_ \/ __|
 | |____| | | |_     \_/\_/ | | | | | | (_| | (_| | | | | | \__ \
  \_____|_|_|\__|            |_| |_|_|_|\__,_|\__,_|_|_|_| |_|___/
                                                                  
           ElWalterSilva • SecOps Automation Toolkit  (v2.0)
"""

ROOT = Path(__file__).resolve().parent

def show_banner():
    console.print(Panel.fit(BANNER, style="magenta"))
    console.print("[bold]ElWalterSilva SecOps Automation Toolkit v2[/bold]\n")

def menu_main():
    console.print("[bold white]Selecciona una opción:[/bold white]")
    console.print(" [cyan]1[/cyan]) Perfiles (pipelines)")
    console.print(" [cyan]2[/cyan]) Herramientas individuales")
    console.print(" [cyan]3[/cyan]) Comprobar dependencias")
    console.print(" [cyan]4[/cyan]) Ver configuración actual")
    console.print(" [cyan]0[/cyan]) Salir")
    return Prompt.ask(">")

def menu_profiles():
    table = Table(title="Perfiles", box=box.SIMPLE_HEAVY)
    table.add_column("#", justify="right")
    table.add_column("Nombre")
    table.add_column("Descripción")
    table.add_row("1", "Recon Rápido", "WhatWeb → WAFW00F → Nmap (vuln)")
    table.add_row("2", "Web Deep", "WhatWeb → WAFW00F → Nikto → Gobuster (+ Dirsearch/WFuzz/Nuclei opcionales)")
    table.add_row("3", "OSINT Usuario", "Sherlock")
    console.print(table)
    return Prompt.ask(">")

def menu_tools():
    table = Table(title="Herramientas", box=box.SIMPLE_HEAVY)
    for i, name in enumerate(["Nmap (vuln)", "Sherlock", "WAFW00F", "Nikto", "WhatWeb", "DirBuster",
                              "cURL", "Gobuster (dir)", "Dirsearch", "WFuzz", "Nuclei"], start=1):
        table.add_row(str(i), name)
    console.print(table)
    console.print(" [cyan]0[/cyan]) Volver")
    return Prompt.ask(">")

def run_profile_quick(cfg, run_dir):
    url = Prompt.ask("URL (https://sitio)")  # para web tools
    target = Prompt.ask("Objetivo para Nmap (IP/host)")
    # WhatWeb
    tools_whatweb(cfg, url, run_dir)
    # WAFW00F
    tools_wafw00f(cfg, url, run_dir)
    # Nmap vuln
    tools_nmap_vuln(cfg, target, run_dir)

def run_profile_webdeep(cfg, run_dir):
    url = Prompt.ask("URL base (https://sitio)")
    # WhatWeb, WAFW00F
    tools_whatweb(cfg, url, run_dir)
    tools_wafw00f(cfg, url, run_dir)
    # Nikto
    tools_nikto(cfg, url, run_dir)
    # Gobuster
    wl = cfg.get("wordlists", {}).get("common", "")
    wl = Prompt.ask(f"Wordlist para Gobuster", default=wl)
    tools_gobuster_dir(cfg, url, wl, run_dir)
    # Dirsearch opcional
    if Confirm.ask("¿Ejecutar Dirsearch también?"):
        wl2 = cfg.get("wordlists", {}).get("medium", wl)
        wl2 = Prompt.ask("Wordlist para Dirsearch", default=wl2)
        tools_dirsearch(cfg, url, wl2, run_dir)
    # WFuzz opcional
    if Confirm.ask("¿Ejecutar WFuzz también?"):
        wl3 = Prompt.ask("Wordlist para WFuzz", default=wl)
        tools_wfuzz(cfg, url, wl3, run_dir)
    # Nuclei opcional
    if Confirm.ask("¿Ejecutar Nuclei (plantillas)?"):
        templates = cfg.get("defaults", {}).get("nuclei_templates", "")
        templates = Prompt.ask("Ruta a templates de Nuclei", default=templates)
        tools_nuclei(cfg, url, templates, run_dir)

def run_profile_sherlock(cfg, run_dir):
    username = Prompt.ask("Usuario (OSINT)")
    site = Prompt.ask("Limitar a sitio (opcional, ej: twitter)", default="").strip() or None
    tools_sherlock(cfg, username, site, run_dir)

def main():
    show_banner()
    cfg = load_config(ROOT / "config.yml")
    ensure_dirs(ROOT / cfg.get("reports_dir", "reports"), ROOT / cfg.get("logs_dir", "logs"))
    while True:
        choice = menu_main()
        if choice == "0":
            break
        elif choice == "4":
            console.print(Panel.fit(json.dumps(cfg, indent=2), title="config.yml"))
        elif choice == "3":
            check_dependencies(cfg)
        elif choice == "2":
            t = menu_tools()
            run_dir = make_run_dir(ROOT / cfg.get("reports_dir", "reports"))
            if t == "0": 
                continue
            elif t == "1":
                target = Prompt.ask("Objetivo (IP/host)")
                tools_nmap_vuln(cfg, target, run_dir)
            elif t == "2":
                user = Prompt.ask("Usuario")
                site = Prompt.ask("Limitar a sitio (opcional)", default="").strip() or None
                tools_sherlock(cfg, user, site, run_dir)
            elif t == "3":
                url = Prompt.ask("URL (https://sitio)")
                tools_wafw00f(cfg, url, run_dir)
            elif t == "4":
                url = Prompt.ask("Host/URL")
                tools_nikto(cfg, url, run_dir)
            elif t == "5":
                url = Prompt.ask("URL (https://sitio)")
                tools_whatweb(cfg, url, run_dir)
            elif t == "6":
                tools_dirbuster(cfg, run_dir)
            elif t == "7":
                url = Prompt.ask("URL")
                head = Confirm.ask("¿Usar HEAD en lugar de GET?")
                tools_curl(cfg, url, head, run_dir)
            elif t == "8":
                url = Prompt.ask("URL base (https://sitio)")
                wl = cfg.get("wordlists", {}).get("common", "")
                wl = Prompt.ask("Wordlist", default=wl)
                tools_gobuster_dir(cfg, url, wl, run_dir)
            elif t == "9":
                url = Prompt.ask("URL base (https://sitio)")
                wl = cfg.get("wordlists", {}).get("medium", "")
                wl = Prompt.ask("Wordlist", default=wl)
                tools_dirsearch(cfg, url, wl, run_dir)
            elif t == "10":
                url = Prompt.ask("URL base (https://sitio/FUZZ)")
                wl = cfg.get("wordlists", {}).get("common", "")
                wl = Prompt.ask("Wordlist", default=wl)
                tools_wfuzz(cfg, url, wl, run_dir)
            elif t == "11":
                url = Prompt.ask("URL base (https://sitio)")
                templates = cfg.get("defaults", {}).get("nuclei_templates", "")
                templates = Prompt.ask("Ruta templates", default=templates)
                tools_nuclei(cfg, url, templates, run_dir)
            else:
                console.print("[red]Opción inválida[/red]")
            aggregate_summary(run_dir)
        elif choice == "1":
            table = menu_profiles()
            run_dir = make_run_dir(ROOT / cfg.get("reports_dir", "reports"))
            if table == "1":
                run_profile_quick(cfg, run_dir)
            elif table == "2":
                run_profile_webdeep(cfg, run_dir)
            elif table == "3":
                run_profile_sherlock(cfg, run_dir)
            else:
                console.print("[red]Perfil inválido[/red]")
            aggregate_summary(run_dir)
        else:
            console.print("[red]Opción inválida[/red]")
    console.print("[green]¡Listo![/green]")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSaliendo...")
