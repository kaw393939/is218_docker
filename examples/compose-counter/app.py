"""Small HTTP/Redis counter used to teach Compose service networking."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import sys

import redis

store = redis.Redis(host=os.getenv("REDIS_HOST", "redis"), port=6379, socket_connect_timeout=2, socket_timeout=2)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in {"/", "/healthz"}:
            self.send_json(404, {"error": "not found"})
            return
        try:
            if self.path == "/healthz":
                store.ping()
                self.send_json(200, {"status": "ok"})
            else:
                visits = store.incr("visits")
                self.send_json(200, {"visits": visits, "redis_host": os.getenv("REDIS_HOST", "redis")})
        except redis.RedisError:
            self.send_json(503, {"error": "Redis is unavailable; retry shortly"})

    def send_json(self, status, data):
        body = (json.dumps(data) + "\n").encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print(f"{self.client_address[0]} {format % args}", file=sys.stdout, flush=True)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
