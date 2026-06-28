"""Tests for port scanner."""

from portview.scanner import PortEntry, ScanResult, scan_ports


class TestPortEntry:
    def test_uptime_seconds(self):
        import time
        e = PortEntry(
            port=3000, pid=1, name="node", cmdline="node app.js",
            status="LISTEN", family="tcp", address="0.0.0.0",
            create_time=time.time() - 30,
        )
        assert "s" in e.uptime_str

    def test_uptime_minutes(self):
        import time
        e = PortEntry(
            port=3000, pid=1, name="node", cmdline="",
            status="LISTEN", family="tcp", address="0.0.0.0",
            create_time=time.time() - 300,
        )
        assert "m" in e.uptime_str

    def test_uptime_no_create_time(self):
        e = PortEntry(
            port=80, pid=1, name="nginx", cmdline="",
            status="LISTEN", family="tcp", address="0.0.0.0",
            create_time=0.0,
        )
        assert e.uptime_str == "—"


class TestScanPorts:
    def test_returns_scan_result(self):
        result = scan_ports()
        assert isinstance(result, ScanResult)
        assert result.scan_time_ms >= 0

    def test_entries_sorted_by_port(self):
        result = scan_ports()
        ports = [e.port for e in result.entries]
        assert ports == sorted(ports)

    def test_filter_nonexistent_port(self):
        # Port 1 is almost certainly not in use
        result = scan_ports(port_filter=1)
        assert len(result.entries) == 0
