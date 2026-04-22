#!/usr/bin/env python3
"""
Network Ping Sweeper - by Jaweria Batool
GitHub  : https://github.com/JaweriaB
LinkedIn: https://www.linkedin.com/in/jaweria-b-263256398

Scans a subnet to discover which hosts are alive using ICMP ping.
Uses multi-threading for fast parallel scanning.

Usage:
    python3 ping_sweeper.py -n 192.168.1
    python3 ping_sweeper.py -n 192.168.1 -o results.txt

ETHICAL NOTICE: Only scan networks you own or have explicit permission to test.
Unauthorized scanning may be illegal in your jurisdiction.
"""

import subprocess
import threading
import argparse
import platform
import sys
import os
from datetime import datetime


# -- Detect OS once at startup — not inside each thread
SYSTEM = platform.system().lower()

# -- Thread-safe shared state
alive_hosts = []
lock = threading.Lock()


def check_ping_available() -> bool:
    """Check that the ping command exists on this system before scanning."""
    try:
        if SYSTEM == "windows":
            subprocess.run(
                ["ping", "-n", "1", "127.0.0.1"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5
            )
        else:
            subprocess.run(
                ["ping", "-c", "1", "127.0.0.1"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5
            )
        return True
    except FileNotFoundError:
        return False
    except Exception:
        return True  # ping exists, failed for another reason


def ping_host(ip: str) -> None:
    """
    Ping a single IP address.
    Appends to alive_hosts (thread-safe) if host responds.
    """
    if SYSTEM == "windows":
        cmd = ["ping", "-n", "1", "-w", "1000", ip]
    else:
        cmd = ["ping", "-c", "1", "-W", "1", ip]

    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=3  # Hard timeout — prevents threads hanging forever
        )
        if result.returncode == 0:
            with lock:
                alive_hosts.append(ip)
                print(f"  [ALIVE] {ip}")
    except subprocess.TimeoutExpired:
        pass  # Host didn't respond — treat as down
    except Exception:
        pass  # Skip unexpected per-host errors silently


def validate_subnet(network: str) -> bool:
    """
    Validate exactly 3 numeric octets, each 0-255.
    '192.168.1' valid. 'abc.def.ghi' and '192.168' are not.
    """
    parts = network.split(".")
    if len(parts) != 3:
        return False
    for part in parts:
        if not part.isdigit():
            return False
        if not (0 <= int(part) <= 255):
            return False
    return True


def validate_output_path(output_file: str) -> bool:
    """
    Verify the output file is writable BEFORE scanning starts.
    Avoids scanning 254 hosts only to fail when saving.
    """
    try:
        with open(output_file, "w") as f:
            pass
        os.remove(output_file)
        return True
    except (PermissionError, OSError):
        return False


def save_results(subnet: str, output_file: str) -> None:
    """Save sweep results to a timestamped text file."""
    try:
        with open(output_file, "w") as f:
            f.write("=" * 50 + "\n")
            f.write("      NETWORK PING SWEEP RESULTS\n")
            f.write("=" * 50 + "\n")
            f.write(f"Subnet  : {subnet}.0/24\n")
            f.write(f"Date    : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Alive   : {len(alive_hosts)} host(s) found\n")
            f.write("=" * 50 + "\n\n")

            if alive_hosts:
                f.write("ALIVE HOSTS:\n")
                f.write("-" * 30 + "\n")
                # Sort by last octet numerically (.2 before .10)
                for host in sorted(alive_hosts,
                                   key=lambda x: int(x.split(".")[-1])):
                    f.write(f"  {host}\n")
            else:
                f.write("No alive hosts found.\n")

            f.write("\n" + "=" * 50 + "\n")
            f.write("ETHICAL NOTICE: Only scan networks you own.\n")
            f.write("=" * 50 + "\n")

        print(f"[+] Results saved to: {output_file}")

    except OSError as e:
        print(f"[-] Could not save results: {e}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Network Ping Sweeper — by Jaweria Batool",
        epilog="Example: python3 ping_sweeper.py -n 192.168.1 -o results.txt"
    )
    parser.add_argument(
        "-n", "--network",
        required=True,
        help="First 3 octets of the subnet (e.g. 192.168.1)"
    )
    parser.add_argument(
        "-o", "--output",
        default="sweep_results.txt",
        help="Output filename for results (default: sweep_results.txt)"
    )
    args = parser.parse_args()

    # Pre-flight check 1: ping command available
    if not check_ping_available():
        print("[-] Error: 'ping' command not found on this system.")
        print("    On Ubuntu/Debian: sudo apt install iputils-ping")
        sys.exit(1)

    # Pre-flight check 2: valid subnet format
    if not validate_subnet(args.network):
        print("[-] Invalid subnet format.")
        print("    Use the first 3 octets only, e.g: 192.168.1")
        print("    Each octet must be a number between 0 and 255.")
        sys.exit(1)

    # Pre-flight check 3: output file writable
    if not validate_output_path(args.output):
        print(f"[-] Cannot write to output file: '{args.output}'")
        print("    Check the path and your permissions.")
        print("    Try: -o results.txt  (saves to current directory)")
        sys.exit(1)

    subnet = args.network
    start_time = datetime.now()

    print("=" * 50)
    print("      NETWORK PING SWEEPER")
    print("      by Jaweria Batool")
    print("=" * 50)
    print(f"[*] Target   : {subnet}.0/24")
    print(f"[*] Range    : {subnet}.1 - {subnet}.254")
    print(f"[*] Threads  : 50 concurrent")
    print(f"[*] Started  : {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    print("[*] Scanning...\n")

    # Launch threads in batches of 50
    threads = []
    for i in range(1, 255):
        ip = f"{subnet}.{i}"
        t = threading.Thread(target=ping_host, args=(ip,), daemon=True)
        threads.append(t)
        t.start()

        if len(threads) >= 50:
            for thread in threads:
                thread.join()
            threads = []

    # Wait for remaining threads
    for thread in threads:
        thread.join()

    elapsed = (datetime.now() - start_time).total_seconds()

    print("\n" + "=" * 50)
    print(f"[*] Sweep complete. {len(alive_hosts)} host(s) alive.")
    print(f"[*] Duration : {elapsed:.2f} seconds")
    save_results(subnet, args.output)
    print("=" * 50)


if __name__ == "__main__":
    main()
