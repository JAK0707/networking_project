"""Simple multi-client TCP chat server and client."""
import socket
import threading


class ChatServer:
    def __init__(self, host="0.0.0.0", port=5000):
        self.host, self.port = host, port
        self.clients = {}  # socket -> nickname
        self.lock = threading.Lock()
        self.sock = None

    def broadcast(self, message: str, sender=None):
        data = (message + "\n").encode()
        with self.lock:
            for c in list(self.clients):
                if c is not sender:
                    try:
                        c.sendall(data)
                    except OSError:
                        self.clients.pop(c, None)

    def handle(self, conn, addr):
        try:
            conn.sendall(b"Enter nickname: ")
            nick = conn.recv(64).decode().strip() or f"{addr[0]}:{addr[1]}"
            with self.lock:
                self.clients[conn] = nick
            self.broadcast(f"* {nick} joined", conn)
            buf = b""
            while True:
                chunk = conn.recv(1024)
                if not chunk:
                    break
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    text = line.decode(errors="ignore").strip()
                    if text:
                        self.broadcast(f"{nick}: {text}", conn)
        except OSError:
            pass
        finally:
            with self.lock:
                nick = self.clients.pop(conn, "someone")
            conn.close()
            self.broadcast(f"* {nick} left")

    def serve(self):
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((self.host, self.port))
        self.sock.listen()
        print(f"Chat server listening on {self.host}:{self.port}")
        try:
            while True:
                conn, addr = self.sock.accept()
                threading.Thread(target=self.handle, args=(conn, addr), daemon=True).start()
        except (KeyboardInterrupt, OSError):
            pass
        finally:
            self.sock.close()


def run_client(host="127.0.0.1", port=5000):
    s = socket.create_connection((host, port))

    def receive():
        while True:
            try:
                data = s.recv(1024)
            except OSError:
                break
            if not data:
                print("\nDisconnected.")
                break
            print(data.decode(errors="ignore"), end="", flush=True)

    threading.Thread(target=receive, daemon=True).start()
    try:
        while True:
            s.sendall((input() + "\n").encode())
    except (KeyboardInterrupt, EOFError, OSError):
        pass
    finally:
        s.close()
