from __future__ import annotations

import argparse
import html
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = 3000
DEFAULT_FILES_DIR = Path(__file__).resolve().parent / "files"
DEFAULT_AUTOINSTALL_FILE = "autoinstall.yaml"


class AutoinstallFileHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, directory: str, autoinstall_file: str, **kwargs):
        self.autoinstall_file = autoinstall_file
        super().__init__(*args, directory=directory, **kwargs)

    def do_GET(self) -> None:
        if self.path in {"/", ""}:
            self._serve_index()
            return

        if self.path == "/autoinstall.yaml":
            self.path = f"/{self.autoinstall_file}"

        super().do_GET()

    def _serve_index(self) -> None:
        file_links = []
        for child in sorted(Path(self.directory).iterdir()):
            if child.is_file():
                name = child.name
                file_links.append(
                    f'<li><a href="/{html.escape(name)}">{html.escape(name)}</a></li>'
                )

        body = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Ubuntu autoinstall file server</title>
    <style>
      body { font-family: sans-serif; margin: 2rem; line-height: 1.5; }
      code { background: #f4f4f4; padding: 0.1rem 0.3rem; border-radius: 4px; }
    </style>
  </head>
  <body>
    <h1>Ubuntu autoinstall file server</h1>
    <p>Use <code>/autoinstall.yaml</code> for the default autoinstall file.</p>
    <ul>
      {links}
    </ul>
  </body>
</html>
""".format(links="\n      ".join(file_links) or "<li>No files found.</li>")
        encoded = body.encode("utf-8")

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Serve Ubuntu autoinstall files over HTTP."
    )
    parser.add_argument(
        "--host",
        default=DEFAULT_HOST,
        help=f"Host interface to bind to. Default: {DEFAULT_HOST}",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"Port to listen on. Default: {DEFAULT_PORT}",
    )
    parser.add_argument(
        "--files-dir",
        type=Path,
        default=DEFAULT_FILES_DIR,
        help=f"Directory to serve. Default: {DEFAULT_FILES_DIR}",
    )
    parser.add_argument(
        "--autoinstall-file",
        default=DEFAULT_AUTOINSTALL_FILE,
        help=(
            "Default file exposed as /autoinstall.yaml. "
            f"Default: {DEFAULT_AUTOINSTALL_FILE}"
        ),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    files_dir = args.files_dir.resolve()

    if not files_dir.exists() or not files_dir.is_dir():
        raise SystemExit(f"Files directory does not exist: {files_dir}")

    autoinstall_path = files_dir / args.autoinstall_file
    if not autoinstall_path.exists() or not autoinstall_path.is_file():
        raise SystemExit(f"Autoinstall file does not exist: {autoinstall_path}")

    handler = partial(
        AutoinstallFileHandler,
        directory=str(files_dir),
        autoinstall_file=args.autoinstall_file,
    )

    with ThreadingHTTPServer((args.host, args.port), handler) as server:
        print("Ubuntu autoinstall file server is running.")
        print(f"Serving directory: {files_dir}")
        print(f"Autoinstall URL: http://{args.host}:{args.port}/autoinstall.yaml")
        print("Press Ctrl+C to stop.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")


if __name__ == "__main__":
    main()
