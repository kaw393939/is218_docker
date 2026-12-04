#!/usr/bin/env bash
# Exercise the book's storage and lifecycle claims on a real Docker Engine.
# Compatible with the Bash 3.2 shipped with macOS and current GNU Bash.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
SCOPE="is218-smoke-$(date +%s)-$$"
TEMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/is218-smoke.XXXXXX")"
QR_IMAGE="$SCOPE-qr:check"
APACHE_IMAGE="$SCOPE-apache:check"
COMMITTED_IMAGE="$SCOPE-committed:check"
QR_STOPPED="$SCOPE-stopped"
QR_FRESH="$SCOPE-fresh"
QR_AUTO="$SCOPE-auto"
APACHE_LIVE="$SCOPE-apache-live"
APACHE_RECREATED="$SCOPE-apache-recreated"
APACHE_BUILT="$SCOPE-apache-built"
DATA_VOLUME="$SCOPE-data"
COMPOSE=(docker compose -p "$SCOPE" -f "$ROOT/compose.yaml" -f "$TEMP_DIR/compose.override.yaml")

cleanup() {
    status=$?
    trap - EXIT INT TERM
    if [ -f "$TEMP_DIR/compose.override.yaml" ]; then
        "${COMPOSE[@]}" down -v --remove-orphans >/dev/null 2>&1 || true
    fi
    for container in "$QR_STOPPED" "$QR_FRESH" "$QR_AUTO" "$APACHE_LIVE" "$APACHE_RECREATED" "$APACHE_BUILT"; do
        docker rm -f "$container" >/dev/null 2>&1 || true
    done
    docker volume rm "$DATA_VOLUME" >/dev/null 2>&1 || true
    docker image rm "$COMMITTED_IMAGE" "$APACHE_IMAGE" "$QR_IMAGE" >/dev/null 2>&1 || true
    rm -rf "$TEMP_DIR"
    exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

fail() {
    printf 'FAIL: %s\n' "$*" >&2
    exit 1
}

# Wait for HTTP readiness and save the response without assuming curl is present.
fetch() {
    python3 - "$1" "$2" <<'PY'
import pathlib, sys, time, urllib.error, urllib.request
url, output = sys.argv[1:]
for attempt in range(30):
    try:
        with urllib.request.urlopen(url, timeout=2) as response:
            pathlib.Path(output).write_bytes(response.read())
        break
    except (OSError, urllib.error.URLError):
        if attempt == 29:
            raise
        time.sleep(0.3)
PY
}

assert_png() {
    python3 - "$1" <<'PY'
from pathlib import Path
import sys
assert Path(sys.argv[1]).read_bytes().startswith(b'\x89PNG\r\n\x1a\n'), 'Expected a PNG file'
PY
}

host_url() {
    mapping="$(docker port "$1" 80/tcp)"
    printf 'http://127.0.0.1:%s/' "${mapping##*:}"
}

printf 'Checking Docker Engine and Compose...\n'
docker info >/dev/null
docker compose version
printf 'Building isolated QR image...\n'
docker build -t "$QR_IMAGE" .

printf 'Checking stopped-container files and a fresh writable layer...\n'
docker run --name "$QR_STOPPED" "$QR_IMAGE" --output /data/kept.png
test "$(docker inspect --format '{{.State.ExitCode}}' "$QR_STOPPED")" = 0
# The batch process has already exited; explicitly stopping it is harmless.
docker stop "$QR_STOPPED" >/dev/null
docker cp "$QR_STOPPED:/data/kept.png" "$TEMP_DIR/kept.png"
assert_png "$TEMP_DIR/kept.png"
docker run --name "$QR_FRESH" "$QR_IMAGE"
if docker cp "$QR_FRESH:/data/kept.png" "$TEMP_DIR/unexpected.png" 2>/dev/null; then
    fail 'A new container unexpectedly inherited another container writable layer'
fi

printf 'Checking automatic container removal...\n'
docker run --rm --name "$QR_AUTO" "$QR_IMAGE" --output /data/temporary.png
if docker inspect "$QR_AUTO" >/dev/null 2>&1; then
    fail 'The --rm container still exists'
fi

printf 'Checking persistence after removing a container...\n'
docker volume create "$DATA_VOLUME" >/dev/null
docker run --rm --mount "type=volume,src=$DATA_VOLUME,dst=/data" "$QR_IMAGE" --output /data/persistent.png
docker run --rm --mount "type=volume,src=$DATA_VOLUME,dst=/data" --entrypoint python "$QR_IMAGE" -c \
    'from pathlib import Path; assert Path("/data/persistent.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")'

printf 'Checking an edited Apache page and a committed replacement image...\n'
docker run -d --name "$APACHE_LIVE" -p 127.0.0.1::80 httpd:2.4-alpine >/dev/null
docker exec "$APACHE_LIVE" sh -c 'printf "%s\n" "IS218: this page was edited inside a container." > /usr/local/apache2/htdocs/index.html'
printf '%s\n' 'IS218: this page was edited inside a container.' > "$TEMP_DIR/expected.html"
fetch "$(host_url "$APACHE_LIVE")" "$TEMP_DIR/edited.html"
cmp "$TEMP_DIR/expected.html" "$TEMP_DIR/edited.html"
docker commit "$APACHE_LIVE" "$COMMITTED_IMAGE" >/dev/null
docker rm -f "$APACHE_LIVE" >/dev/null
docker run -d --name "$APACHE_RECREATED" -p 127.0.0.1::80 "$COMMITTED_IMAGE" >/dev/null
fetch "$(host_url "$APACHE_RECREATED")" "$TEMP_DIR/recreated.html"
cmp "$TEMP_DIR/expected.html" "$TEMP_DIR/recreated.html"

printf 'Checking the reproducible Apache Dockerfile example...\n'
test -f examples/httpd/Dockerfile || fail 'Missing examples/httpd/Dockerfile'
test -f examples/httpd/index.html || fail 'Missing examples/httpd/index.html'
docker build -t "$APACHE_IMAGE" examples/httpd
docker run -d --name "$APACHE_BUILT" -p 127.0.0.1::80 "$APACHE_IMAGE" >/dev/null
fetch "$(host_url "$APACHE_BUILT")" "$TEMP_DIR/built.html"
cmp examples/httpd/index.html "$TEMP_DIR/built.html"

printf 'Checking Compose QR generation, Apache serving, and retained volumes...\n'
# Choose a free loopback port rather than using the classroom's usual port 8080.
GALLERY_PORT="$(python3 - <<'PY'
import socket
with socket.socket() as listener:
    listener.bind(('127.0.0.1', 0))
    print(listener.getsockname()[1])
PY
)"
export GALLERY_PORT
export FILL_COLOR=black BACK_COLOR=white
cat > "$TEMP_DIR/compose.override.yaml" <<YAML
services:
  qr:
    image: $QR_IMAGE
  gallery:
    image: $APACHE_IMAGE
YAML
"${COMPOSE[@]}" up -d
fetch "http://127.0.0.1:$GALLERY_PORT/" "$TEMP_DIR/listing.html"
FIRST_PNG="$(python3 - "$TEMP_DIR/listing.html" <<'PY'
from html.parser import HTMLParser
from pathlib import Path
import sys
class PNGLinks(HTMLParser):
    links = []
    def handle_starttag(self, tag, attributes):
        for key, value in attributes:
            if tag == 'a' and key == 'href' and value.endswith('.png'):
                self.links.append(value)
parser = PNGLinks()
parser.feed(Path(sys.argv[1]).read_text())
assert parser.links, 'Apache did not list a QR PNG'
print(parser.links[0])
PY
)"
fetch "http://127.0.0.1:$GALLERY_PORT/$FIRST_PNG" "$TEMP_DIR/shared.png"
assert_png "$TEMP_DIR/shared.png"
"${COMPOSE[@]}" down
"${COMPOSE[@]}" up -d
fetch "http://127.0.0.1:$GALLERY_PORT/$FIRST_PNG" "$TEMP_DIR/retained.png"
cmp "$TEMP_DIR/shared.png" "$TEMP_DIR/retained.png"

printf 'PASS: Docker lifecycle, storage, Apache edits/images, and Compose persistence.\n'
