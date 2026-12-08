import socket
import threading
import unittest

from netlab.benchmark import benchmark
from netlab.client import request
from netlab.protocol import receive_message, send_message
from netlab.server import serve


class NetworkTests(unittest.TestCase):
    def setUp(self):
        self.listener = socket.socket()
        self.listener.bind(("127.0.0.1", 0))
        self.listener.listen(32)
        self.port = self.listener.getsockname()[1]
        self.stop = threading.Event()
        self.thread = threading.Thread(target=serve, args=(self.listener, self.stop))
        self.thread.start()

    def tearDown(self):
        self.stop.set()
        self.thread.join(10)
        self.listener.close()
        self.assertFalse(self.thread.is_alive())

    def test_round_trip(self):
        result = request("127.0.0.1", self.port, 42)
        self.assertEqual(result["sum"], 42 + result["server_number"])

    def test_fragmented_frame(self):
        with socket.create_connection(("127.0.0.1", self.port), timeout=3) as sock:
            sock.sendall(b'{"num')
            sock.sendall(b'ber": 7}\n')
            result = receive_message(sock)
            self.assertEqual(result["sum"], 7 + result["server_number"])

    def test_bad_number(self):
        with socket.create_connection(("127.0.0.1", self.port), timeout=3) as sock:
            send_message(sock, {"number": 101})
            self.assertIn("error", receive_message(sock))

    def test_concurrent_clients(self):
        result = benchmark("127.0.0.1", self.port, 24, 4)
        self.assertEqual(result["successes"], 24)
        self.assertGreaterEqual(result["p95_ms"], 0)

    def test_client_validation(self):
        with self.assertRaises(ValueError):
            request("127.0.0.1", self.port, True)


if __name__ == "__main__":
    unittest.main()
