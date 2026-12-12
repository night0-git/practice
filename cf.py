#!/usr/bin/env python3
"""Codeforces test runner and Competitive Companion listener."""

import argparse
import json
import signal
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


def parse_cases(text: str) -> list[tuple[str | None, str, str | None]]:
    """Parse === / --- delimited test cases, falling back to a single raw input."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").splitlines(keepends=True)
    blocks: list[tuple[str | None, list[str]]] = []
    for line in lines:
        s = line.strip()
        if s == "===" or s.startswith("=== "):
            blocks.append((s[3:].strip() or None, []))
        else:
            if not blocks:
                blocks.append((None, []))
            blocks[-1][1].append(line)

    # Ignore leading blank lines before the first === and a dangling trailing ===.
    if len(blocks) > 1 and blocks[0][0] is None and not "".join(blocks[0][1]).strip():
        blocks.pop(0)
    if len(blocks) > 1 and not "".join(blocks[-1][1]).strip():
        blocks.pop()
    if not blocks:
        return [(None, "", None)]

    cases = []
    for label, body in blocks:
        for i, line in enumerate(body):
            if line.strip() == "---":
                cases.append((label, "".join(body[:i]), "".join(body[i + 1 :])))
                break
        else:
            cases.append((label, "".join(body), None))
    return cases


def normalize(text: str) -> list[str]:
    lines = [line.rstrip() for line in text.splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def format_exit(code: int) -> str:
    if code < 0:
        try:
            return signal.Signals(-code).name
        except ValueError:
            return f"signal {-code}"
    return f"exit {code}"


def print_block(title: str, lines: list[str]) -> None:
    print(f"{title}:")
    for line in lines or ["<empty>"]:
        print(f"  {line}")


def run_cases(binary: str, input_path: Path, timeout: float) -> int:
    if not input_path.is_file():
        print(f"Note: {input_path} not found, reading from stdin", file=sys.stderr)
        return 2 if subprocess.run([binary]).returncode == 0 else 1

    cases = parse_cases(input_path.read_text(encoding="utf-8"))
    passed = failed = 0
    printed = False

    def emit(header: str | None, blocks: list[tuple[str, list[str]]], raw: str = "") -> None:
        nonlocal printed
        if printed:
            print()
        printed = True
        if header:
            print(header)
        if raw:
            print(raw, end="" if raw.endswith("\n") else "\n")
        for title, lines in blocks:
            print_block(title, lines)

    for idx, (label, inp, expected) in enumerate(cases, start=1):
        name = f"Case {idx}" + (f" ({label})" if label else "")
        inp_lines = inp.rstrip("\n").splitlines()
        try:
            proc = subprocess.run(
                [binary],
                input=inp,
                text=True,
                errors="replace",
                capture_output=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired as exc:
            failed += 1
            stderr = (
                exc.stderr.decode("utf-8", errors="replace")
                if isinstance(exc.stderr, bytes)
                else (exc.stderr or "")
            )
            blocks = [("Input", inp_lines)]
            if stderr:
                blocks.append(("Stderr", stderr.rstrip("\n").splitlines()))
            emit(f"{name}: TLE (limit {timeout:g}s)", blocks)
            continue

        stderr_blocks = [("Stderr", proc.stderr.rstrip("\n").splitlines())] if proc.stderr else []

        if proc.returncode != 0:
            failed += 1
            emit(f"{name}: RE ({format_exit(proc.returncode)})", [("Input", inp_lines), *stderr_blocks])
        elif expected is None:
            emit(f"{name}:" if len(cases) > 1 else None, stderr_blocks, raw=proc.stdout)
        else:
            exp_lines = normalize(expected)
            act_lines = normalize(proc.stdout)
            if act_lines == exp_lines:
                passed += 1
                if stderr_blocks:
                    emit(f"{name}:", stderr_blocks)
            else:
                failed += 1
                emit(
                    f"{name}: FAIL",
                    [("Input", inp_lines), ("Expected", exp_lines), ("Output", act_lines), *stderr_blocks],
                )

    if failed:
        if len(cases) > 1:
            print(f"\n{failed}/{len(cases)} failed")
        return 1
    if passed:
        unchecked = len(cases) - passed
        suffix = f" ({unchecked} unchecked)" if unchecked else ""
        if printed:
            print()
        print(f"{passed}/{passed} passed{suffix}")
        return 0
    return 2


def fetch_cases(input_path: Path, port: int) -> int:
    received = False

    def ensure_nl(text: str) -> str:
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        return text if (not text or text.endswith("\n")) else text + "\n"

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            nonlocal received
            raw = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            try:
                payload = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                self.send_response(400)
                self.end_headers()
                print(f"Error: invalid JSON payload ({exc})", file=sys.stderr)
                return

            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")

            name = payload.get("name", "unknown problem")
            tests = payload.get("tests", [])
            if not tests:
                print(f'No sample tests found for "{name}".')
            else:
                content = "".join(
                    f"===\n{ensure_nl(t.get('input', ''))}---\n{ensure_nl(t.get('output', ''))}"
                    for t in tests
                )
                input_path.write_text(content, encoding="utf-8")
                print(f'Wrote {len(tests)} test case(s) for "{name}" to {input_path}.')
            received = True

        def log_message(self, format: str, *args: object) -> None:
            return

    class Server(HTTPServer):
        allow_reuse_address = True

    try:
        server = Server(("127.0.0.1", port), Handler)
    except OSError as exc:
        print(f"Error: could not listen on port {port} ({exc})", file=sys.stderr)
        return 1

    print(f"Listening for Competitive Companion on http://127.0.0.1:{port} ... (Ctrl-C to cancel)")
    try:
        while not received:
            server.handle_request()
        return 0
    except KeyboardInterrupt:
        print("\nCancelled.")
        return 130
    finally:
        server.server_close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Codeforces test runner and fetcher.")
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="Run a compiled binary against test cases.")
    run_p.add_argument("binary", help="Path to the compiled binary.")
    run_p.add_argument("input", nargs="?", default="input.txt", help="Test file path.")
    run_p.add_argument("--timeout", type=float, default=2.0, help="Per-case timeout in seconds.")

    fetch_p = sub.add_parser("fetch", help="Listen once for Competitive Companion test cases.")
    fetch_p.add_argument("input", nargs="?", default="input.txt", help="Output test file path.")
    fetch_p.add_argument("--port", type=int, default=10043, help="Local port to listen on.")

    args = parser.parse_args()
    if args.command == "run":
        return run_cases(args.binary, Path(args.input), args.timeout)
    return fetch_cases(Path(args.input), args.port)


if __name__ == "__main__":
    raise SystemExit(main())
