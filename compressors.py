from compression import bz2, lzma, zlib, zstd
from typing import Callable


def compress_bz2(data: bytes) -> bytes:
    return bz2.compress(data, 9)


def compress_lzma(data: bytes) -> bytes:
    return lzma.compress(data, preset=9 | lzma.PRESET_EXTREME)


def compress_zlib(data: bytes) -> bytes:
    return zlib.compress(data, zlib.Z_BEST_COMPRESSION, -15)


def compress_zstd(data: bytes) -> bytes:
    return zstd.compress(data, zstd.CompressionParameter.compression_level.bounds()[1])


COMPRESSORS: list[tuple[str, Callable]] = [
    ("bz2", compress_bz2),
    ("lzma", compress_lzma),
    ("zlib", compress_zlib),
    ("zstd", compress_zstd),
]
