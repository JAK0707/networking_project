"""Command line interface: python -m netkit <command>"""
import argparse
import socket
from . import __version__, scanner, sweep, chat


def main(argv=None):
    p = argparse.ArgumentParser(prog="netkit", description="Small networking toolkit")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("scan", help="TCP port scan")
    s.add_argument("host")
    s.add_argument("-s", "--start", type=int, default=1)
    s.add_argument("-e", "--end", type=int, default=1024)
    s.add_argument("-t", "--timeout", type=float, default=0.5)
    s.add_argument("-b", "--banner", action="store_true", help="grab banners")

    w = sub.add_parser("sweep", help="ping sweep a CIDR range")
    w.add_argument("cidr", help="e.g. 192.168.1.0/24")

    sv = sub.add_parser("serve", help="run chat server")
    sv.add_argument("--host", default="0.0.0.0")
    sv.add_argument("--port", type=int, default=5000)

    c = sub.add_parser("connect", help="join a chat server")
    c.add_argument("--host", default="127.0.0.1")
    c.add_argument("--port", type=int, default=5000)

    a = p.parse_args(argv)

    if a.cmd == "scan":
        print(f"Scanning {a.host} ports {a.start}-{a.end} ...")
        open_ports = scanner.scan(a.host, a.start, a.end, a.timeout)
        if not open_ports:
            print("No open ports found.")
        for port in open_ports:
            name = scanner.COMMON_SERVICES.get(port) or _service(port)
            line = f"{port}/tcp open  {name}"
            if a.banner:
                b = scanner.grab_banner(a.host, port)
                line += f"  | {b}" if b else ""
            print(line)
    elif a.cmd == "sweep":
        print(f"Sweeping {a.cidr} ...")
        for h in sweep.sweep(a.cidr):
            print(f"{h} is up")
    elif a.cmd == "serve":
        chat.ChatServer(a.host, a.port).serve()
    elif a.cmd == "connect":
        chat.run_client(a.host, a.port)


def _service(port):
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return "unknown"
