"""Rich terminal display for port scan results."""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from portview.scanner import ScanResult

console = Console()

# Known service names for common ports
KNOWN_SERVICES: dict[int, str] = {
    22: "SSH",
    80: "HTTP",
    443: "HTTPS",
    3000: "Dev Server",
    3306: "MySQL",
    5000: "Flask",
    5173: "Vite",
    5432: "PostgreSQL",
    5500: "Live Server",
    6379: "Redis",
    8000: "Uvicorn",
    8080: "HTTP Alt",
    8443: "HTTPS Alt",
    8888: "Jupyter",
    9000: "PHP-FPM",
    9090: "Prometheus",
    27017: "MongoDB",
}


def get_service_hint(port: int, name: str) -> str:
    """Get a human-friendly service hint."""
    if port in KNOWN_SERVICES:
        return KNOWN_SERVICES[port]
    # Infer from process name
    lower = name.lower()
    if "node" in lower:
        return "Node.js"
    if "python" in lower:
        return "Python"
    if "java" in lower:
        return "Java"
    if "nginx" in lower:
        return "Nginx"
    if "docker" in lower:
        return "Docker"
    return ""


def print_table(result: ScanResult, show_cmd: bool = False) -> None:
    """Print port scan results as a rich table."""
    if not result.entries:
        console.print("[dim]No listening ports found.[/dim]")
        return

    title = Text("🔍 portview", style="bold cyan")

    table = Table(title=title, show_edge=False, pad_edge=False, expand=True)
    table.add_column("Port", style="bold green", justify="right", width=7)
    table.add_column("Proto", width=5)
    table.add_column("PID", justify="right", style="dim", width=7)
    table.add_column("Process", style="bold")
    table.add_column("Service", style="cyan")
    table.add_column("Uptime", justify="right", style="yellow")
    if show_cmd:
        table.add_column("Command", style="dim", max_width=50, overflow="ellipsis")

    for entry in result.entries:
        hint = get_service_hint(entry.port, entry.name)
        row = [
            str(entry.port),
            entry.family.upper(),
            str(entry.pid) if entry.pid else "—",
            entry.name,
            hint,
            entry.uptime_str,
        ]
        if show_cmd:
            row.append(entry.cmdline or "—")
        table.add_row(*row)

    panel = Panel(table, border_style="dim", padding=(0, 1))
    console.print()
    console.print(panel)
    console.print(
        f"  [dim]{len(result.entries)} ports • "
        f"scanned in {result.scan_time_ms:.0f}ms[/dim]"
    )
    console.print()


def print_single(result: ScanResult, port: int) -> None:
    """Print detailed info about a single port."""
    entries = [e for e in result.entries if e.port == port]
    if not entries:
        console.print(f"[yellow]Port {port} is not in use.[/yellow]")
        return

    for entry in entries:
        console.print()
        console.print(f"[bold green]:{entry.port}[/bold green] ({entry.family.upper()})")
        console.print(f"  Process: [bold]{entry.name}[/bold] (PID {entry.pid})")
        if entry.cmdline:
            console.print(f"  Command: [dim]{entry.cmdline}[/dim]")
        hint = get_service_hint(entry.port, entry.name)
        if hint:
            console.print(f"  Service: [cyan]{hint}[/cyan]")
        console.print(f"  Address: {entry.address}")
        console.print(f"  Uptime:  [yellow]{entry.uptime_str}[/yellow]")
    console.print()
