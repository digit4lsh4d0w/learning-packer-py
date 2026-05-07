import base64
from typing import Callable


def encode_b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


def encode_b85(data: bytes) -> str:
    return base64.b85encode(data).decode()


ENCODERS: list[tuple[str, Callable]] = [
    ("base64", encode_b64),
    ("base85", encode_b85),
]
