import socket
import threading
import time
import unittest

from netkit import scanner, chat


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class ScannerTests(unittest.TestCase):
    def test_detects_open_and_closed_port(self):
        srv = socket.socket()
        srv.bind(("127.0.0.1", 0))
        srv.listen()
        port = srv.getsockname()[1]
        try:
            self.assertTrue(scanner.check_port("127.0.0.1", port))
            self.assertIn(port, scanner.scan("127.0.0.1", port, port))
        finally:
            srv.close()
        self.assertFalse(scanner.check_port("127.0.0.1", port))


class ChatTests(unittest.TestCase):
    def test_message_is_broadcast(self):
        port = free_port()
        server = chat.ChatServer("127.0.0.1", port)
        threading.Thread(target=server.serve, daemon=True).start()
        time.sleep(0.3)

        a = socket.create_connection(("127.0.0.1", port))
        b = socket.create_connection(("127.0.0.1", port))
        a.recv(64); b.recv(64)
        a.sendall(b"alice\n"); time.sleep(0.1)
        b.sendall(b"bob\n"); time.sleep(0.1)
        a.sendall(b"hello\n")
        b.settimeout(2)
        received = b""
        while b"alice: hello" not in received:
            received += b.recv(1024)
        self.assertIn(b"alice: hello", received)
        a.close(); b.close()


if __name__ == "__main__":
    unittest.main()
