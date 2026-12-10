My place to practice Codeforces and Leetcode. Solution files are named after the problem's index (e.g 96A on Codeforces and 123 on Leetcode). With the Makefile, you can have quite a convenient flow:

```bash
# Runs the last edited file.
make
# Runs a specific file.
make 96A # CF
make 123 # LC
```

Input will be read from `input.txt` (you can change that if you want), otherwise from stdin.

Codeforces and Leetcode have different problem index so the correct file will be run, even if there is duplicate the later edited file will be run. For Leetcode, it will copy to clipboard the correct solution snippet (trim away `main()` if it exists), you then can paste into the browser and run tests.

> Note: Only C17, C++23, and Rust (2024 edition) are supported by the Makefile.
