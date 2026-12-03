"""Multithreaded TCP port scanner."""
import socket
from concurrent.futures import ThreadPoolExecutor

COMMON_SERVICES = {21: "ftp", 22: "ssh", 23: "telnet", 25: "smtp", 53: "dns",
                   80: "http", 110: "pop3", 143: "imap", 443: "https",
                   3306: "mysql", 5432: "postgresql", 8080: "http-alt"}


def check_port(host: str, port: int, timeout: float = 0.5) -> bool:
    """Return True if a TCP connection to host:port succeeds."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except (OSError, socket.timeout):
        return False


def grab_banner(host: str, port: int, timeout: float = 1.0) -> str:
    """Try to read a short banner from an open port."""
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            s.settimeout(timeout)
            return s.recv(128).decode(errors="ignore").strip()
    except (OSError, socket.timeout):
        return ""


def scan(host: str, start: int, end: int, timeout: float = 0.5, workers: int = 100):
    """Scan ports start..end (inclusive). Returns sorted list of open ports."""
    ip = socket.gethostbyname(host)
    ports = range(start, end + 1)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = pool.map(lambda p: (p, check_port(ip, p, timeout)), ports)
    return sorted(p for p, ok in results if ok)
