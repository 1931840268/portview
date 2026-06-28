"""CLI entry point for portview."""

from __future__ import annotations

import json
import sys

from portview.display import console, print_single, print_table
from portview.scanner import scan_ports


def main() -> None:
    """See what's running on your ports.

    Usage:
        portview              Show all listening ports
        portview 3000         Show what's on port 3000
        portview --kill 8080  Kill the process on port 8080
        portview --json       Output JSON
        portview --cmd        Show full command lines
        portview --udp        Include UDP ports
    """
    args = sys.argv[1:]

    # Flags
    output_json = False
    show_cmd = False
    include_udp = False
    kill_port: int | None = None
    port_filter: int | None = None

    i = 0
    while i < len(args):
        arg = args[i]
        if arg in ("--help", "-h"):
            _print_help()
            sys.exit(0)
        elif arg == "--json":
            output_json = True
        elif arg == "--cmd":
            show_cmd = True
        elif arg == "--udp":
            include_udp = True
        elif arg == "--kill":
            i += 1
            if i >= len(args):
                console.print("[red]--kill requires a port number[/red]")
                sys.exit(2)
            kill_port = int(args[i])
        elif arg.isdigit():
            port_filter = int(arg)
        else:
            console.print(f"[red]Unknown argument: {arg}[/red]")
            sys.exit(2)
        i += 1

    # Kill mode
    if kill_port is not None:
        _kill_port(kill_port)
        return

    # Scan
    result = scan_ports(port_filter=port_filter, include_udp=include_udp)

    # Output
    if output_json:
        data = [
            {
                "port": e.port,
                "pid": e.pid,
                "process": e.name,
                "family": e.family,
                "address": e.address,
                "command": e.cmdline,
            }
            for e in result.entries
        ]
        print(json.dumps(data, indent=2))
    elif port_filter is not None:
        print_single(result, port_filter)
    else:
        print_table(result, show_cmd=show_cmd)


def _kill_port(port: int) -> None:
    """Kill the process occupying a port."""
    import psutil

    result = scan_ports(port_filter=port)
    if not result.entries:
        console.print(f"[yellow]Port {port} is not in use.[/yellow]")
        return

    for entry in result.entries:
        if entry.pid:
            try:
                proc = psutil.Process(entry.pid)
                proc.terminate()
                console.print(
                    f"[green]Terminated[/green] {entry.name} "
                    f"(PID {entry.pid}) on port {port}"
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
                console.print(f"[red]Cannot kill PID {entry.pid}: {e}[/red]")


def _print_help() -> None:
    console.print(
        "[bold]portview[/bold] — See what's running on your ports.\n\n"
        "Usage:\n"
        "  [cyan]portview[/cyan]              Show all listening ports\n"
        "  [cyan]portview 3000[/cyan]         What's on port 3000?\n"
        "  [cyan]portview --kill 8080[/cyan]  Kill process on port 8080\n"
        "  [cyan]portview --json[/cyan]       Output as JSON\n"
        "  [cyan]portview --cmd[/cyan]        Show full command lines\n"
        "  [cyan]portview --udp[/cyan]        Include UDP ports\n"
    )
