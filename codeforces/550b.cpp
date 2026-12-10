#include <algorithm>
#include <iostream>
#include <limits>
#include <span>
#include <vector>

constexpr int MAX = std::numeric_limits<int>::max();
constexpr int MIN = std::numeric_limits<int>::min();

int solve(int idx, int picked, int min, int max, int sum,
          std::span<const int> a, int l, int r, int x) {
    int count = 0;

    if (picked >= 2 && sum >= l && sum <= r && max - min >= x) {
        count++;
    }

    for (size_t i = idx; i < a.size(); i++) {
        int cur = a[i];
        count += solve(i + 1, picked + 1, std::min(min, cur),
                       std::max(max, cur), sum + cur, a, l, r, x);
    }

    return count;
}

int main() {
    int n, l, r, x;
    std::cin >> n >> l >> r >> x;

    std::vector<int> a(n);
    for (int i = 0; i < n; i++) {
        std::cin >> a[i];
    }

    std::cout << solve(0, 0, MAX, MIN, 0, a, l, r, x);
}
