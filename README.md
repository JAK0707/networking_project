# NetKit – Minor Networking Project

A small Python networking toolkit that demonstrates core socket-programming concepts
using only the standard library (no dependencies).

## Features
| Command  | What it does | Concepts |
|----------|--------------|----------|
| `scan`   | Multithreaded TCP port scanner with optional banner grabbing | TCP handshake, sockets, thread pools |
| `sweep`  | Ping sweep of a CIDR range to find live hosts | ICMP, subnetting, `ipaddress` module |
| `serve` / `connect` | Multi-client TCP chat room | Client–server model, threading, broadcasting |

## Requirements
Python 3.8+

## Usage
```bash
# Port scan (ports 1-1024 by default)
python -m netkit scan scanme.nmap.org -s 1 -e 100 --banner

# Ping sweep
python -m netkit sweep 192.168.1.0/24

# Chat: terminal 1
python -m netkit serve --port 5000
# Chat: terminals 2 and 3
python -m netkit connect --host 127.0.0.1 --port 5000
```

## Run tests
```bash
python -m unittest discover tests -v
```

## Project structure
```
netkit/
  scanner.py   # port scanner
  sweep.py     # ping sweep
  chat.py      # chat server + client
  cli.py       # argparse CLI
tests/
  test_netkit.py
```

## Ideas for extension
- UDP scanning, traceroute, DNS lookup tool
- Encrypted chat using `ssl`
- Save scan results as JSON/CSV

## Disclaimer
Only scan hosts and networks you own or have permission to test.

## License
MIT
