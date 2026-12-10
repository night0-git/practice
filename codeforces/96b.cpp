#include <algorithm>
#include <iostream>
#include <limits>

// 4444477777 is the largest possible answer for n <= 10^9.

constexpr long long INF = std::numeric_limits<long long>::max();

long long solve(long long n, long long cur, long long n_4, long long n_7) {
    if (cur >= n && n_4 == n_7) {
        return cur;
    }

    if (n_4 + n_7 == 10) {
        return INF;
    }

    return std::min(solve(n, cur * 10 + 4, n_4 + 1, n_7),
                    solve(n, cur * 10 + 7, n_4, n_7 + 1));
}

int main() {
    long long n;
    std::cin >> n;

    std::cout << solve(n, 0, 0, 0);

    return 0;
}
