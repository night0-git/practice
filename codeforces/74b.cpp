#include <algorithm>
#include <iostream>
#include <string>

int main() {
    int n, m, k;
    bool to_head;
    std::string is_stopping;

    std::cin >> n >> m >> k;
    m--; k--; // to 0-based
    std::string dummy;
    std::cin >> dummy >> dummy;
    to_head = dummy == "head";
    std::cin >> is_stopping;

    int caught_minute = 0;
    bool just_stopped = false;
    for (int i = 0; i < static_cast<int>(is_stopping.size()); i++) {
        if (is_stopping[i] == '1') {
            just_stopped = true;
            m = -1;
        } else if (just_stopped) {
            // Spawn on the opposite end of controller's direction.
            m = to_head ? n - 1 : 0;
            just_stopped = false;
        } else {
            // Try to increase the distance.
            m = std::clamp(m > k ? m + 1 : m - 1, 0, n - 1);
        }

        k += to_head ? -1 : +1;
        if (k < 0 || k >= n) {
            to_head = !to_head;
            k = k < 0 ? 1 : n - 2;
        }

        if (k == m) {
            caught_minute = i + 1;
            break;
        }
    }

    if (caught_minute) {
        std::cout << "Controller " << caught_minute;
    } else {
        std::cout << "Stowaway";
    }

    return 0;
}
