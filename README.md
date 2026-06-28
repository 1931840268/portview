# portview

> **See what's running on your ports. Beautiful, cross-platform, instant.**

[![CI](https://github.com/1931840268/portview/actions/workflows/ci.yml/badge.svg)](https://github.com/1931840268/portview/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/portview?style=flat-square)](https://pypi.org/project/portview/)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue?style=flat-square)]()
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)]()

---

"Port 3000 is already in use." Sound familiar?

**portview** shows you exactly what's on every port — process name, PID, uptime, service type — in one beautiful command. Cross-platform (macOS, Linux, Windows), zero config.

## Install

```bash
pip install portview
```

## Usage

```bash
portview
```

```
🔍 portview
┌──────────────────────────────────────────────────────────────────┐
│  Port  Proto    PID  Process        Service       Uptime         │
│  3000  TCP    12345  node           Dev Server      2h 34m       │
│  5432  TCP      789  postgres       PostgreSQL    since boot     │
│  8000  TCP    45678  python         Uvicorn            15m       │
│  8888  TCP    90123  jupyter        Jupyter         1h 12m       │
│  9090  TCP    11111  prometheus     Prometheus         4d 2h     │
└──────────────────────────────────────────────────────────────────┘
  5 ports • scanned in 12ms
```

### Check a specific port

```bash
portview 3000
```

```
:3000 (TCP)
  Process: node (PID 12345)
  Command: node .next/standalone/server.js
  Service: Dev Server
  Address: 0.0.0.0
  Uptime:  2h 34m
```

### Kill a port

```bash
portview --kill 8080
```

```
Terminated node (PID 12345) on port 8080
```

### More options

```bash
portview --json          # JSON output for scripting
portview --cmd           # Show full command lines
portview --udp           # Include UDP ports
portview 3000            # Single port detail
portview --kill 8080     # Kill process on port
```

## Why not `lsof` / `netstat` / `ss`?

| Tool | Cross-platform | Pretty | One command | Kill |
|------|:-:|:-:|:-:|:-:|
| `lsof -i` | ❌ macOS/Linux | ❌ | ❌ needs flags | ❌ |
| `netstat -tlnp` | ⚠️ varies | ❌ | ❌ needs flags | ❌ |
| `ss -tlnp` | ❌ Linux only | ❌ | ❌ needs flags | ❌ |
| **portview** | ✅ all | ✅ | ✅ | ✅ |

## Features

- **Cross-platform** — Windows, macOS, Linux. Same command everywhere.
- **Beautiful output** — Rich tables with colors, service detection, uptime.
- **Zero config** — Just run `portview`. No flags needed.
- **Service detection** — Recognizes 20+ common dev services by port/process name.
- **Kill mode** — `--kill PORT` terminates the process instantly.
- **JSON output** — `--json` for CI/scripting integration.
- **Fast** — Scan completes in <20ms on most systems.

## License

MIT
