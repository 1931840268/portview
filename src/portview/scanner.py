"""Cross-platform port scanning using psutil."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import psutil


@dataclass(frozen=True, slots=True)
class PortEntry:
    """A single listening port with its process info."""

    port: int
    pid: int
    name: str
    cmdline: str
    status: str
    family: str  # "tcp" or "udp"
    address: str  # bind address
    create_time: float = 0.0

    @property
    def uptime_str(self) -> str:
        """Human-readable uptime."""
        if self.create_time <= 0:
            return "—"
        delta = int(time.time() - self.create_time)
        if delta < 60:
            return f"{delta}s"
        if delta < 3600:
            return f"{delta // 60}m"
        if delta < 86400:
            return f"{delta // 3600}h {(delta % 3600) // 60}m"
        return f"{delta // 86400}d {(delta % 86400) // 3600}h"


@dataclass
class ScanResult:
    """Result of a port scan."""

    entries: list[PortEntry] = field(default_factory=list)
    scan_time_ms: float = 0.0


def scan_ports(
    port_filter: int | None = None,
    include_udp: bool = False,
) -> ScanResult:
    """Scan all listening ports on this machine.

    Args:
        port_filter: If set, only return entries for this specific port.
        include_udp: Include UDP sockets (default: TCP only).
    """
    start = time.time()
    entries: list[PortEntry] = []
    seen: set[tuple[str, int, int]] = set()

    kinds = ["tcp"]
    if include_udp:
        kinds.append("udp")

    for conn in psutil.net_connections(kind="inet"):
        # Only listening ports (or UDP bound)
        if conn.status not in ("LISTEN", "NONE"):
            continue

        family = "udp" if conn.type == 2 else "tcp"
        if family not in kinds:
            continue

        laddr = conn.laddr
        if not laddr:
            continue

        port = laddr.port
        if port_filter is not None and port != port_filter:
            continue

        pid = conn.pid or 0
        key = (family, port, pid)
        if key in seen:
            continue
        seen.add(key)

        # Get process info
        name = "—"
        cmdline = ""
        create_time = 0.0
        if pid:
            try:
                proc = psutil.Process(pid)
                name = proc.name()
                cmd_parts = proc.cmdline()
                cmdline = " ".join(cmd_parts[:4])  # First 4 parts
                if len(cmd_parts) > 4:
                    cmdline += " ..."
                create_time = proc.create_time()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        entries.append(PortEntry(
            port=port,
            pid=pid,
            name=name,
            cmdline=cmdline,
            status=conn.status,
            family=family,
            address=laddr.ip or "0.0.0.0",
            create_time=create_time,
        ))

    entries.sort(key=lambda e: e.port)
    elapsed = (time.time() - start) * 1000

    return ScanResult(entries=entries, scan_time_ms=elapsed)
