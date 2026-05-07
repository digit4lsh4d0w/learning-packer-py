import argparse
import base64
import re
import sys
from compression import bz2, lzma, zlib, zstd
from pathlib import Path

from compressors import COMPRESSORS
from encoders import ENCODERS

TEMPLATES = {
    "raw": "{data}",
    "base64": """exec(__import__("base64").b64decode("{data}"))""",
    "base85": """exec(__import__("base64").b85decode("{data}"))""",
    "bz2_base64": """exec(__import__("compression.bz2").bz2.decompress(__import__("base64").b64decode("{data}")))""",
    "bz2_base85": """exec(__import__("compression.bz2").bz2.decompress(__import__("base64").b85decode("{data}")))""",
    "lzma_base64": """exec(__import__("compression.lzma").lzma.decompress(__import__("base64").b64decode("{data}")))""",
    "lzma_base85": """exec(__import__("compression.lzma").lzma.decompress(__import__("base64").b85decode("{data}")))""",
    "zlib_base64": """exec(__import__("compression.zlib").zlib.decompress(__import__("base64").b64decode("{data}"),-15))""",
    "zlib_base85": """exec(__import__("compression.zlib").zlib.decompress(__import__("base64").b85decode("{data}"),-15))""",
    "zstd_base64": """exec(__import__("compression.zstd").zstd.decompress(__import__("base64").b64decode("{data}")))""",
    "zstd_base85": """exec(__import__("compression.zstd").zstd.decompress(__import__("base64").b85decode("{data}")))""",
}


def generate_candidates(data: bytes) -> list[tuple[str, str]]:
    candidates: list[tuple[str, str]] = [
        ("raw", data.decode()),
    ]

    # Сначала только простые кодировки
    for encoder_name, encoder_fn in ENCODERS:
        payload = encoder_fn(data)
        output = TEMPLATES[encoder_name].format(data=payload)
        candidates.append((encoder_name, output))

    # Затем кодировки со сжатием
    for compressor_name, compressor_fn in COMPRESSORS:
        try:
            compressed = compressor_fn(data)
        except Exception:
            continue

        for encoder_name, encoder_fn in ENCODERS:
            method = f"{compressor_name}_{encoder_name}"

            if method not in TEMPLATES:
                continue

            payload = encoder_fn(compressed)
            output = TEMPLATES[method].format(data=payload)
            candidates.append((method, output))

    return candidates


def pack_file(input_path: Path, output_path: Path) -> None:
    data = input_path.read_bytes()

    candidates = generate_candidates(data)
    if not candidates:
        print("Error: no methods produced valid output", file=sys.stderr)
        sys.exit(1)

    candidates.sort(key=lambda x: len(x[1]))

    for method, output in candidates:
        ratio = len(output.encode()) / len(data) * 100
        print(f"{method:15s} {len(data)} -> {len(output)} bytes ({ratio:.1f}%)")

    best_method, best_output = candidates[0]
    print(f"\nBest: {best_method}")

    if output_path:
        output_path.write_text(best_output)


def unpack_file(input_path: Path, output_path: Path) -> None:
    script = input_path.read_text()

    m = re.search(r"""\.b(64|85)decode\((["'])(.*?)\2\)""", script)

    if not m:
        output_path.write_text(script)
        print(f"Unpacked (raw): {len(script)} bytes")
        return

    encoding = m.group(1)
    payload = m.group(3)
    prefix = script[: m.start()]

    decoded = (base64.b64decode if encoding == "64" else base64.b85decode)(payload)

    if "compression.bz2" in prefix:
        data = bz2.decompress(decoded)
        method = f"bz2_base{encoding}"
    elif "compression.lzma" in prefix:
        data = lzma.decompress(decoded)
        method = f"lzma_base{encoding}"
    elif "compression.zlib" in prefix:
        data = zlib.decompress(decoded, -15)
        method = f"zlib_base{encoding}"
    elif "compression.zstd" in prefix:
        data = zstd.decompress(decoded)
        method = f"zstd_base{encoding}"
    else:
        data = decoded
        method = f"base{encoding}"

    output_path.write_bytes(data)
    print(f"Unpacked ({method}): {len(script)} -> {len(data)} bytes")


def main():
    parser = argparse.ArgumentParser(prog="packer", description="Simple zlib packer")
    subparsers = parser.add_subparsers(dest="command", required=True)

    pack_parser = subparsers.add_parser("pack", help="Pack file")
    pack_parser.add_argument("input", type=Path, help="Input file")
    pack_parser.add_argument("output", type=Path, help="Output file")

    unpack_parser = subparsers.add_parser("unpack", help="Unpack file")
    unpack_parser.add_argument("input", type=Path, help="Input file")
    unpack_parser.add_argument("output", type=Path, help="Output file")

    args = parser.parse_args()

    if args.command == "pack":
        if not args.input.exists():
            print(f"Error: {args.input} not found", file=sys.stderr)
            sys.exit(1)
        pack_file(args.input, args.output)

    elif args.command == "unpack":
        if not args.input.exists():
            print(f"Error: {args.input} not found", file=sys.stderr)
            sys.exit(1)
        unpack_file(args.input, args.output)


if __name__ == "__main__":
    main()
