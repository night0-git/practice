My place to practice Codeforces and Leetcode. Solution files are named after the problem's index (e.g 96A on Codeforces and 123 on Leetcode). With the Makefile, you can have quite a convenient flow:

```bash
# Picks a random unsolved problem.
make new
# Runs the last edited file
make
# Runs a specific file
make 96A # CF
make 123 # LC
```

> Codeforces and Leetcode have different problem indices so the right file will be run (on collisions, the later-edited file wins). On a successful run, the solution is copied to the clipboard (for Leetcode, only the solution code will be kept).

For Codeforces, test cases are read from `input.txt`. To quickly populate `input.txt` with all test cases you can use the [Competitive Companion](https://github.com/jmerle/competitive-companion) extension. First, `make fetch` to start listening on its port, then click the extension icon in the browser on the problem page (the green plus) to send the test cases and they will get written for you.

Otherwise, you can write some tests yourself with this format for them to get parsed correctly:

```
===
<input>
---
<expected>
===
<input>
---
<expected>
```

A single plain input is also accepted, for which output will simply be printed to stdout.

> Note: Only support C17, C++23, and Rust (2024 edition).
