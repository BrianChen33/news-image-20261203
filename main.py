#!/usr/bin/env python3
"""Graded entrypoint for make.fun news-image-20261203 (stdlib only).

Copies the pre-rendered entry.png from this repository into the output
directory and validates it: PNG magic bytes, size <= 1 MiB, dimensions
<= 1024x1024, and full chunk/CRC structure (stdlib zlib) -- validated
BEFORE copying, and the written file is re-verified (exists, same
SHA-256) after copying.

Output directory: $MAKEFUN_OUTPUT_DIR, else /output (created with
makedirs if missing). If neither is usable the program fails loudly;
it NEVER silently falls back to the script's own directory (v1 did
that and could report success with /output/entry.png absent).

Prints the output path, byte size, dimensions and SHA-256. Exits
non-zero on any failure. No network, no third-party imports.
"""
import binascii
import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1024 * 1024
MAX_DIM = 1024


def validate_png(path):
    """Full structural validation of a PNG file. Returns (width, height).

    Checks: magic bytes, size bound, IHDR first with sane dimensions,
    every chunk's length/CRC (zlib.crc32 over type+data), presence of
    at least one IDAT, IEND present as the last chunk, no trailing bytes.
    Raises ValueError on any failure.
    """
    with open(path, "rb") as f:
        data = f.read()
    if len(data) > MAX_BYTES:
        raise ValueError("entry.png exceeds 1 MiB: %d bytes" % len(data))
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: %s" % path)
    pos = 8
    width = height = None
    seen_idat = False
    seen_iend = False
    first = True
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("truncated PNG chunk header: %s" % path)
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        if pos + 12 + length > len(data):
            raise ValueError("truncated PNG chunk %r: %s" % (ctype, path))
        chunk_data = data[pos + 8:pos + 8 + length]
        crc_stored = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
        crc_actual = binascii.crc32(ctype)
        crc_actual = binascii.crc32(chunk_data, crc_actual) & 0xFFFFFFFF
        if crc_actual != crc_stored:
            raise ValueError("PNG chunk %r CRC mismatch: %s" % (ctype, path))
        if first:
            if ctype != b"IHDR":
                raise ValueError("missing IHDR chunk: %s" % path)
            if length != 13:
                raise ValueError("bad IHDR length %d: %s" % (length, path))
            width, height = struct.unpack(">II", chunk_data[:8])
            if width == 0 or height == 0:
                raise ValueError("PNG has zero dimension: %s" % path)
            first = False
        if ctype == b"IDAT":
            seen_idat = True
        if ctype == b"IEND":
            if length != 0:
                raise ValueError("bad IEND length %d: %s" % (length, path))
            seen_iend = True
            pos += 12 + length
            break
        pos += 12 + length
    if first:
        raise ValueError("missing IHDR chunk: %s" % path)
    if not seen_idat:
        raise ValueError("PNG has no IDAT chunk: %s" % path)
    if not seen_iend:
        raise ValueError("PNG missing IEND chunk: %s" % path)
    if pos != len(data):
        raise ValueError("trailing bytes after PNG IEND: %s" % path)
    return width, height


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def resolve_outdir():
    """$MAKEFUN_OUTPUT_DIR, else /output (created if missing).

    Raises ValueError if neither is usable. Never the script directory.
    """
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if outdir:
        try:
            os.makedirs(outdir, exist_ok=True)
        except OSError as exc:
            raise ValueError("cannot create MAKEFUN_OUTPUT_DIR %r: %s"
                             % (outdir, exc))
        return outdir
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError as exc:
        raise ValueError("cannot create /output: %s" % exc)
    return "/output"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        raise ValueError("entry.png not found next to main.py: %s" % src)
    # Validate BEFORE copying: magic, dimensions, size, chunk/CRC structure.
    width, height = validate_png(src)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError("entry.png exceeds 1024x1024: %dx%d"
                         % (width, height))
    src_sha = sha256_file(src)
    src_size = os.path.getsize(src)
    outdir = resolve_outdir()
    dst = os.path.join(outdir, "entry.png")
    if os.path.abspath(dst) != os.path.abspath(src):
        shutil.copyfile(src, dst)
    # Verify the written file: exists, same bytes, same SHA-256.
    if not os.path.isfile(dst):
        raise ValueError("output file missing after copy: %s" % dst)
    dst_sha = sha256_file(dst)
    if dst_sha != src_sha:
        raise ValueError("output SHA-256 mismatch after copy: %s != %s"
                         % (dst_sha, src_sha))
    if os.path.getsize(dst) != src_size:
        raise ValueError("output size mismatch after copy: %s" % dst)
    print("output: %s" % dst)
    print("bytes: %d" % src_size)
    print("dimensions: %dx%d" % (width, height))
    print("sha256: %s" % src_sha)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        sys.exit(1)
