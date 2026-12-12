#include <algorithm>
#include <iostream>
#include <span>
#include <vector>

long long max_points(std::span<const int> a, int max) {
    int n = a.size();
    std::vector<int> freq(max + 1, 0);
    for (int i = 0; i < n; i++) {
        freq[a[i]]++;
    }

    // Stores best score choosing only values <= i.
    std::vector<long long> dp(freq.size(), 0);
    // Base case
    dp[1] = freq[1];
    for (int val = 2; val < static_cast<int>(dp.size()); val++) {
        long long total = 1LL * val * freq[val];
        dp[val] = std::max(dp[val - 1], dp[val - 2] + total);
    }

    return dp[max];
}

int main() {
    int n;
    std::cin >> n;
    std::vector<int> a(n);
    int max = 0;
    for (int i = 0; i < n; i++) {
        std::cin >> a[i];
        if (a[i] > max) {
            max = a[i];
        }
    }

    std::cout << max_points(a, max);

    return 0;
}
