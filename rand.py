#!/usr/bin/env python3
"""Problem randomizer."""

import argparse
import json
import os
import pathlib
import random
import re
import shlex
import shutil
import subprocess
import urllib.request
import webbrowser
from dataclasses import dataclass

READ_PATH = pathlib.Path("./lists")
WRITE_PATH = READ_PATH / ".state/solved.json"
CACHE_PATH = pathlib.Path("./.cache")
CF_PATH = pathlib.Path("./codeforces")
LC_PATH = pathlib.Path("./leetcode")

CF_API_URL = "https://codeforces.com/api/problemset.problems"
LC_GRAPHQL_URL = "https://leetcode.com/graphql"

PROB_RE = re.compile(r"\b[1-9][0-9]*(?:[A-Za-z][A-Za-z0-9]*)?\b")
CF_RE = re.compile(r"^([1-9][0-9]*)([A-Za-z][A-Za-z0-9]*)$")
LC_RE = re.compile(r"^[1-9][0-9]*$")

LC_QUERY = """
query ($limit: Int, $skip: Int) {
  questionList(categorySlug: "", limit: $limit, skip: $skip, filters: {}) {
    totalNum
    data {
      questionFrontendId
      title
      titleSlug
      difficulty
      isPaidOnly
      topicTags { name }
    }
  }
}
"""


@dataclass
class Problem:
    id: str
    source: str
    title: str
    url: str
    difficulty: str | None = None


def is_cf(pid: str) -> bool:
    return CF_RE.match(pid) is not None


def scan_lists(paths: list[str] | None = None) -> list[pathlib.Path]:
    # Accepts both file and directory, only read *.txt.
    targets = (
        [READ_PATH / p if (READ_PATH / p).exists() else pathlib.Path(p) for p in paths]
        if paths
        else [READ_PATH]
    )
    lists: list[pathlib.Path] = []
    for p in targets:
        if p.is_dir():
            lists.extend(f for f in sorted(p.rglob("*.txt")) if f.is_file())
        elif p.is_file() and p.suffix == ".txt":
            lists.append(p)
    return lists


def scan_problems(path: pathlib.Path) -> list[str]:
    problems: list[str] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.split("#", 1)[0].strip()
            if line:
                problems.extend(p.upper() for p in PROB_RE.findall(line))
    return problems


def scan_attempted_problems() -> set[str]:
    cf = {
        f.stem.upper() for f in CF_PATH.iterdir() if f.is_file() and CF_RE.match(f.stem)
    }
    lc = {f.stem for f in LC_PATH.iterdir() if f.is_file() and LC_RE.match(f.stem)}
    return cf | lc


def atomic_write(path: pathlib.Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f"{path.suffix}.tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def save(solved: set[str]) -> None:
    data = {
        "codeforces": sorted(p for p in solved if is_cf(p)),
        "leetcode": sorted((p for p in solved if not is_cf(p)), key=int),
    }
    atomic_write(WRITE_PATH, json.dumps(data, indent=2) + "\n")


def sync(entries: list[str]) -> None:
    attempted = scan_attempted_problems()
    save(attempted)
    entries[:] = [p for p in entries if p not in attempted]


def fetch_cf() -> dict[str, dict]:
    req = urllib.request.Request(CF_API_URL, headers={"User-Agent": "rand.py"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        problems = json.loads(resp.read())["result"]["problems"]
    return {
        f"{p['contestId']}{p['index']}".upper(): {
            "title": p["name"],
            "rating": p.get("rating"),
            "tags": p.get("tags", []),
            "contest_id": p["contestId"],
            "index": p["index"],
        }
        for p in problems
        if "contestId" in p and "index" in p
    }


def fetch_lc() -> dict[str, dict]:
    catalog: dict[str, dict] = {}
    skip = 0
    while True:
        body = json.dumps(
            {"query": LC_QUERY, "variables": {"limit": 1000, "skip": skip}}
        ).encode()
        req = urllib.request.Request(
            LC_GRAPHQL_URL,
            data=body,
            headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            qlist = json.loads(resp.read())["data"]["questionList"]
        batch = qlist["data"]
        for q in batch:
            catalog[str(q["questionFrontendId"])] = {
                "title": q["title"],
                "slug": q["titleSlug"],
                "difficulty": q["difficulty"],
                "paid_only": q["isPaidOnly"],
                "tags": [t["name"] for t in q["topicTags"]],
            }
        skip += len(batch)
        if not batch or skip >= qlist["totalNum"]:
            break
    return catalog


def fetch_problem(pid: str, refresh: bool = False) -> Problem:
    cf = is_cf(pid)
    cache_file = CACHE_PATH / ("cf_problems.json" if cf else "lc_problems.json")
    catalog = (
        json.loads(cache_file.read_text(encoding="utf-8"))
        if cache_file.is_file() and not refresh
        else {}
    )

    if pid not in catalog:
        catalog = fetch_cf() if cf else fetch_lc()
        atomic_write(cache_file, json.dumps(catalog))

    meta = catalog[pid]
    if cf:
        url = f"https://codeforces.com/problemset/problem/{meta['contest_id']}/{meta['index']}"
        diff = str(meta["rating"]) if meta.get("rating") is not None else None
        return Problem(pid, "CF", meta["title"], url, diff)

    url = f"https://leetcode.com/problems/{meta['slug']}/"
    return Problem(pid, "LC", meta["title"], url, meta.get("difficulty"))


def print_problem(problem: Problem) -> None:
    suffix = f" ({problem.difficulty})" if problem.difficulty else ""
    print(f"[{problem.source}] {problem.id}. {problem.title}{suffix}")
    print(f"URL: {problem.url}")


def open_browser(url: str) -> None:
    browser = os.environ.get("BROWSER")
    if browser:
        subprocess.Popen(
            [*shlex.split(browser), url],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    else:
        webbrowser.open(url)


def copy_to_clipboard(text: str) -> None:
    for cmd in (
        ["wl-copy"],
        ["xclip", "-selection", "clipboard"],
        ["xsel", "--clipboard", "--input"],
    ):
        if shutil.which(cmd[0]):
            subprocess.run(cmd, input=text, text=True, check=True)
            return
    raise RuntimeError("no clipboard tool found (wl-copy, xclip, xsel)")


def create_file(problem: Problem, ext: str) -> pathlib.Path:
    folder = CF_PATH if problem.source == "CF" else LC_PATH
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{problem.id.lower()}.{ext}"
    with open(path, "x", encoding="utf-8") as f:
        if ext == "rs" and problem.source == "LC":
            f.write("struct Solution;\n")
    return path


def pick(
    paths: list[str] | None = None,
    refresh: bool = False,
    should_open: bool = False,
    should_copy: bool = False,
    ext: str | None = None,
) -> int:
    lists = scan_lists(paths)
    if not lists:
        print("No list found, import a txt file containing problem IDs to pick from")
        return 1

    entries = list(dict.fromkeys(p for path in lists for p in scan_problems(path)))
    if not entries:
        print("No problem found, import a txt file containing problem IDs to pick from")
        return 1

    # Code folders are always the source of truth.
    sync(entries)
    if not entries:
        print("All problems have been attempted")
        return 0

    problem = fetch_problem(random.choice(entries), refresh=refresh)
    print_problem(problem)
    if ext:
        path = create_file(problem, ext)
        save(scan_attempted_problems())
        print(f"Created {path}")
    if should_open:
        open_browser(problem.url)
        print(f"Opened {problem.url}")
    if should_copy:
        copy_to_clipboard(problem.url)
        print(f"Copied {problem.url} to clipboard")

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Problem randomizer.")
    parser.add_argument(
        "lists",
        nargs="*",
        help=f"List file(s) or folder(s) under {READ_PATH} (default: {READ_PATH}).",
    )
    parser.add_argument(
        "--refresh", action="store_true", help="Refresh cached metadata."
    )
    parser.add_argument(
        "-o", "--open", action="store_true", help="Open in $BROWSER."
    )
    parser.add_argument(
        "-c", "--copy", action="store_true", help="Copy link to clipboard"
    )
    parser.add_argument(
        "-f",
        "--file",
        choices=("c", "cpp", "rs"),
        help="Create a solution file for the picked problem.",
    )
    args = parser.parse_args()

    return pick(
        args.lists or None,
        refresh=args.refresh,
        should_open=args.open,
        should_copy=args.copy,
        ext=args.file,
    )


if __name__ == "__main__":
    raise SystemExit(main())
