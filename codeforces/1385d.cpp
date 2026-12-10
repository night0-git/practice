#include <iostream>
#include <string>
#include <string_view>
#include <algorithm>

int cost_to_make_s_full_of_c(std::string_view s, char c) {
    int count = 0;
    for (char ch : s) {
        if (ch != c) {
            count++;
        }
    }
    return count;
}

int solve(std::string_view s, char c) {
    if (s.size() == 1) {
        return s[0] == c ? 0 : 1;
    }

    int m = s.size() / 2;

    int cost1 = cost_to_make_s_full_of_c(s.substr(0, m), c);
    cost1 += solve(s.substr(m, m), c + 1);

    int cost2 = cost_to_make_s_full_of_c(s.substr(m, m), c);
    cost2 += solve(s.substr(0, m), c + 1);

    return std::min(cost1, cost2);
}

int main() {
    int t;
    std::cin >> t;

    while (t--) {
        int n;
        std::string s;
        std::cin >> n >> s;

        std::cout << solve(s, 'a') << "\n";
    }

    return 0;
}
