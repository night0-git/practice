#include <iostream>
#include <span>
#include <vector>

std::vector<int> num_admissible_temps(std::span<const int> l,
                                      std::span<const int> r,
                                      std::span<const int> a,
                                      std::span<const int> b, int k) {
    // First element in both prefix arrays is dummy for simplicity.
    std::vector<int> freq(200002);
    std::vector<int> num_admissible(200002, 0); // from 1 to i

    for (size_t i = 0; i < l.size(); i++) {
        freq[l[i]] += 1;
        freq[r[i] + 1] -= 1;
    }
    for (size_t i = 1; i < freq.size(); i++) {
        freq[i] += freq[i - 1];
        num_admissible[i] += num_admissible[i - 1] + (freq[i] >= k);
    }

    std::vector<int> results(a.size(), 0);
    for (size_t i = 0; i < a.size(); i++) {
        results[i] = num_admissible[b[i]] - num_admissible[a[i] - 1];
    }

    return results;
}

int main() {
    int n, k, q;
    std::cin >> n >> k >> q;

    std::vector<int> l(n);
    std::vector<int> r(n);
    std::vector<int> a(q);
    std::vector<int> b(q);

    for (int i = 0; i < n; i++) {
        std::cin >> l[i];
        std::cin >> r[i];
    }
    for (int i = 0; i < q; i++) {
        std::cin >> a[i];
        std::cin >> b[i];
    }

    std::vector<int> results = num_admissible_temps(l, r, a, b, k);
    for (int i = 0; i < q; i++) {
        std::cout << results[i] << "\n";
    }

    return 0;
}
