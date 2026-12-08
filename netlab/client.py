"""TCP request client with application-level latency measurement."""
import argparse
import json
import socket
import time

from .protocol import receive_message, send_message, valid_number


def request(host, port, number, timeout=5):
    if not valid_number(number):
        raise ValueError("number must be an integer from 1 to 100")
    start = time.perf_counter()
    with socket.create_connection((host, port), timeout=timeout) as sock:
        send_message(sock, {"number": number})
        reply = receive_message(sock)
    other = reply.get("server_number")
    if not valid_number(other) or type(reply.get("sum")) is not int or reply["sum"] != number + other:
        raise ValueError("invalid server response")
    return {**reply, "latency_ms": (time.perf_counter() - start) * 1000}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=7000)
    parser.add_argument("--number", type=int, default=42)
    args = parser.parse_args()
    try:
        print(json.dumps(request(args.host, args.port, args.number), indent=2))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Request failed: {exc}\n")


if __name__ == "__main__":
    main()
