"""Bounded concurrent TCP server for an isolated lab."""
import argparse
import logging
import random
import socket
from concurrent.futures import ThreadPoolExecutor
from threading import BoundedSemaphore

from .protocol import receive_message, send_message, valid_number

LOG = logging.getLogger(__name__)


def handle(conn, address):
    with conn:
        conn.settimeout(5)
        try:
            request = receive_message(conn)
            number = request.get("number")
            if not valid_number(number):
                raise ValueError("number must be an integer from 1 to 100")
            other = random.randint(1, 100)
            send_message(conn, {"server_number": other, "sum": number + other})
            LOG.info("peer=%s status=ok", address)
        except (ValueError, OSError) as exc:
            LOG.warning("peer=%s status=error type=%s", address, type(exc).__name__)
            try:
                send_message(conn, {"error": "invalid request or connection failure"})
            except OSError:
                pass


def serve(listener, stop, workers=16):
    if workers < 1:
        raise ValueError("workers must be positive")
    slots = BoundedSemaphore(workers)
    listener.settimeout(0.2)

    def run(conn, address):
        try:
            handle(conn, address)
        finally:
            slots.release()

    with ThreadPoolExecutor(max_workers=workers) as pool:
        while not stop.is_set():
            try:
                conn, address = listener.accept()
            except socket.timeout:
                continue
            if not slots.acquire(blocking=False):
                conn.close()
                LOG.warning("peer=%s status=busy", address)
                continue
            pool.submit(run, conn, address)


def main():
    from threading import Event
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=7000)
    parser.add_argument("--workers", type=int, default=16)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind((args.host, args.port))
        listener.listen(64)
        LOG.info("listening on %s", listener.getsockname())
        try:
            serve(listener, Event(), args.workers)
        except KeyboardInterrupt:
            LOG.info("server stopped")


if __name__ == "__main__":
    main()
