"""Generate a PNG QR code without contacting the encoded website.

Adapted from kaw393939/module7_is601 for the IS218 Docker book.
"""

import argparse
from datetime import datetime, timezone
import logging
import os
from pathlib import Path
import sys
from urllib.parse import urlsplit
from uuid import uuid4

from PIL import ImageColor
import qrcode
from qrcode.exceptions import DataOverflowError


def is_valid_url(value: str) -> bool:
    """Accept an HTTP(S) URL with a hostname, without embedded credentials."""
    try:
        parsed = urlsplit(value)
        # Accessing port also rejects malformed and out-of-range port numbers.
        parsed.port
        return bool(
            parsed.scheme in {"http", "https"}
            and parsed.hostname
            and parsed.username is None
            and parsed.password is None
            and not any(character.isspace() or ord(character) < 32 for character in value)
        )
    except ValueError:
        return False


def generate_qr_code(
    data: str, path: Path, fill_color: str = "black", back_color: str = "white"
) -> Path:
    """Create parent folders and save a PNG; an explicit path replaces that file."""
    if not is_valid_url(data):
        raise ValueError("URL must use http:// or https:// and include a hostname without credentials")
    if ImageColor.getrgb(fill_color) == ImageColor.getrgb(back_color):
        raise ValueError("FILL_COLOR and BACK_COLOR must be different")
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)
    image = qr.make_image(fill_color=fill_color, back_color=back_color)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as destination:
        image.save(destination, format="PNG")
    return path


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    parser = argparse.ArgumentParser(description="Generate a PNG QR code from an HTTP(S) URL.")
    parser.add_argument("--url", default="https://www.njit.edu", help="URL to encode (no network request is made)")
    parser.add_argument("--output", type=Path, help="Exact PNG output path; replaces an existing file")
    args = parser.parse_args(argv)
    if not is_valid_url(args.url):
        parser.error("--url must use http:// or https:// and include a hostname without credentials")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = args.output or Path(os.getenv("QR_CODE_DIR", "qr_codes")) / f"QRCode_{timestamp}_{uuid4().hex[:8]}.png"
    try:
        result = generate_qr_code(
            args.url, output, os.getenv("FILL_COLOR", "black"), os.getenv("BACK_COLOR", "white")
        )
    except (OSError, ValueError, DataOverflowError) as error:
        logging.error("Could not create QR code: %s", error)
        return 1
    logging.info("QR code saved to %s", result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
