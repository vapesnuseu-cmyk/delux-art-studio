"""Serve Delux Art's dist directory on localhost with seekable video and audio."""
from argparse import ArgumentParser
from email.utils import formatdate
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
import mimetypes
import re


ROOT = Path(__file__).resolve().with_name("dist").resolve()
TYPES = {".mp4": "video/mp4", ".m4a": "audio/mp4", ".vtt": "text/vtt; charset=utf-8",
         ".svg": "image/svg+xml", ".webp": "image/webp", ".woff2": "font/woff2",
         ".txt": "text/plain; charset=utf-8", ".html": "text/html; charset=utf-8"}


def single_range(header, size):
    """Return inclusive endpoints, or raise ValueError for unsupported/invalid ranges."""
    m = re.fullmatch(r"bytes=(\d*)-(\d*)", header.strip(), flags=re.IGNORECASE | re.ASCII)
    if not m or not size or not (m[1] or m[2]):
        raise ValueError
    if not m[1]:
        suffix = int(m[2])
        if not suffix:
            raise ValueError
        return max(0, size - suffix), size - 1
    start = int(m[1])
    stop = min(int(m[2]), size - 1) if m[2] else size - 1
    if start > stop:
        raise ValueError
    return start, stop


class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        self.serve(head=False)

    def do_HEAD(self):
        self.serve(head=True)

    def serve(self, head):
        try:
            request = urlsplit(self.path)
            rel = unquote(request.path, errors="strict").lstrip("/")
            if request.scheme or request.netloc or ":" in rel or "\\" in rel or "\x00" in rel:
                raise ValueError
            path = (ROOT / rel).resolve()
            path.relative_to(ROOT)
            if path.is_dir():
                if not request.path.endswith("/"):
                    redirect = "/" + quote(path.relative_to(ROOT).as_posix(), safe="/") + "/"
                    if request.query:
                        redirect += "?" + request.query
                    self.send_response(301)
                    self.send_header("Location", redirect)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                path = (path / "index.html").resolve()
                path.relative_to(ROOT)
            if not path.is_file():
                return self.send_error(404)
            handle = path.open("rb")
        except (ValueError, UnicodeError, OSError, RuntimeError):
            return self.send_error(404)

        with handle:
            import os
            stat = os.fstat(handle.fileno())
            size = stat.st_size
            header = self.headers.get("Range")
            start, end = 0, size - 1
            if header is not None:
                try:
                    start, end = single_range(header, size)
                except ValueError:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.send_header("Accept-Ranges", "bytes")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return

            self.send_response(206 if header is not None else 200)
            self.send_header("Content-Type", TYPES.get(path.suffix.lower()) or
                             mimetypes.guess_type(str(path))[0] or "application/octet-stream")
            self.send_header("Accept-Ranges", "bytes")
            if header is not None:
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            length = end - start + 1
            self.send_header("Content-Length", str(length))
            self.send_header("Last-Modified", formatdate(stat.st_mtime, usegmt=True))
            self.end_headers()
            if not head and length:
                handle.seek(start)
                try:
                    while length:
                        chunk = handle.read(min(128 * 1024, length))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        length -= len(chunk)
                except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
                    pass  # Browsers cancel open streams when the playhead moves.


if __name__ == "__main__":
    args = ArgumentParser(description=__doc__)
    args.add_argument("--port", type=int, default=8138)
    port = args.parse_args().port
    if not (ROOT / "index.html").is_file():
        args.error("dist/index.html is missing; build the site first")
    with ThreadingHTTPServer(("127.0.0.1", port), Preview) as server:
        print(f"Serving Delux Art at http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
