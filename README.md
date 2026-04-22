# Network Ping Sweeper

A lightweight, multi-threaded network discovery tool that identifies active hosts on a subnet using ICMP ping. Built in pure Python with no external dependencies.

---

## Overview

Network reconnaissance is a foundational skill in both IT administration and cybersecurity. This tool automates the process of discovering which hosts are alive on a given subnet — a task that would take minutes manually but completes in seconds with threaded scanning.

Built entirely with Python's standard library, it runs on Linux, Windows, and macOS without any `pip install` required.

---

## Tech Stack

| Component | Detail |
|---|---|
| Language | Python 3.x |
| Libraries | `subprocess`, `threading`, `argparse`, `platform`, `datetime` |
| Dependencies | None — standard library only |
| Platform | Linux, Windows, macOS |

---

## Features

- **Multi-threaded scanning** — processes up to 50 hosts concurrently for fast results
- **Cross-platform** — automatically detects OS and uses the correct `ping` syntax
- **Save to file** — exports timestamped results to a `.txt` report
- **Clean CLI** — argument-driven interface with input validation
- **Thread-safe output** — uses a lock to prevent race conditions on shared state

---

## Usage

```bash
# Scan a subnet (scans .1 through .254)
python3 ping_sweeper.py -n 192.168.1

# Save results to a custom file
python3 ping_sweeper.py -n 192.168.1 -o results.txt

# Scan a different subnet
python3 ping_sweeper.py -n 10.0.0
```

### Arguments

| Argument | Description | Required | Default |
|---|---|---|---|
| `-n` / `--network` | First 3 octets of the target subnet | Yes | — |
| `-o` / `--output` | Output filename for results | No | `sweep_results.txt` |

---

## Sample Output

```
==================================================
      NETWORK PING SWEEPER
      by Jaweria Batool
==================================================
[*] Scanning : 192.168.1.1 - 192.168.1.254
[*] Started  : 2025-04-01 14:22:10
==================================================
[*] Scanning...

  [ALIVE] 192.168.1.1
  [ALIVE] 192.168.1.25
  [ALIVE] 192.168.1.101
  [ALIVE] 192.168.1.105

==================================================
[*] Sweep complete. 4 host(s) alive.
[+] Results saved to: sweep_results.txt
==================================================
```

**Output file (`sweep_results.txt`):**
```
==================================================
      NETWORK PING SWEEP RESULTS
==================================================
Subnet  : 192.168.1.0/24
Date    : 2025-04-01 14:22:13
Alive   : 4 host(s) found
==================================================

ALIVE HOSTS:
------------------------------
  192.168.1.1
  192.168.1.25
  192.168.1.101
  192.168.1.105
```

---

## How It Works

1. Takes the first 3 octets of a subnet as input (e.g. `192.168.1`)
2. Iterates over all 254 host addresses (`.1` → `.254`)
3. Spawns a thread per host, capped at 50 concurrent threads
4. Each thread calls the system's native `ping` command via `subprocess`
5. A threading lock ensures only one thread writes to the results list at a time
6. On completion, results are printed to console and written to file with timestamp

---

## Challenges Overcome

**1. Race conditions on shared output list**
Initially, multiple threads writing to `alive_hosts` simultaneously caused duplicate entries and occasional crashes. Fixed by wrapping all writes in a `threading.Lock()`, ensuring only one thread appends at a time.

**2. Cross-platform ping syntax differences**
Linux uses `ping -c 1 -W 1` while Windows uses `ping -n 1 -w 500`. Used `platform.system()` to detect the OS at runtime and build the correct command — making the script genuinely portable without maintaining two versions.

**3. Threads outliving the batch**
The first implementation launched all 254 threads at once, which caused the system to slow significantly on low-RAM machines. Implemented a batching approach: launch 50, join all 50, then continue — keeping resource usage predictable.

---

## Requirements

```bash
# Verify Python version (3.x required)
python3 --version

# No pip install needed — all standard library
```

---

## Ethical Notice

> Only scan networks you own or have **explicit written permission** to test.
> Unauthorized network scanning may violate computer crime laws in your jurisdiction.
> This tool is intended for **learning, lab environments, and authorized testing only.**

---

## Author

**Jaweria Batool**
Self-taught Python developer | Linux | Networking | Cybersecurity
[GitHub](https://github.com/JaweriaB) · [LinkedIn](https://www.linkedin.com/in/jaweria-b-263256398)

