"""Bounded newline-delimited JSON messages over a TCP byte stream."""
import json

MAX_FRAME = 4096


def send_message(sock, message):
    data = json.dumps(message, separators=(",", ":")).encode("utf-8") + b"\n"
    if len(data) > MAX_FRAME:
        raise ValueError("frame too large")
    sock.sendall(data)


def receive_message(sock):
    # One request/response per connection; no pipelining.
    with sock.makefile("rb") as stream:
        data = stream.readline(MAX_FRAME + 1)
    if not data or len(data) > MAX_FRAME or not data.endswith(b"\n"):
        raise ValueError("missing or oversized frame")
    message = json.loads(data)
    if not isinstance(message, dict):
        raise ValueError("expected JSON object")
    return message


def valid_number(value):
    return type(value) is int and 1 <= value <= 100
