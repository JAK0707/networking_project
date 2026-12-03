"""Ping sweep for a CIDR network using the system `ping` command."""
import ipaddress
import platform
import subprocess
from concurrent.futures import ThreadPoolExecutor


def ping(ip: str, timeout: int = 1) -> bool:
    system = platform.system().lower()
    if system == "windows":
        cmd = ["ping", "-n", "1", "-w", str(timeout * 1000), ip]
    else:
        cmd = ["ping", "-c", "1", "-W", str(timeout), ip]
    try:
        return subprocess.run(cmd, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL).returncode == 0
    except FileNotFoundError:
        return False


def sweep(cidr: str, workers: int = 64, timeout: int = 1):
    """Return list of live hosts in the given CIDR range (e.g. 192.168.1.0/24)."""
    hosts = [str(h) for h in ipaddress.ip_network(cidr, strict=False).hosts()]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        alive = pool.map(lambda h: (h, ping(h, timeout)), hosts)
    return [h for h, ok in alive if ok]
