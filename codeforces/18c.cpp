#include <iostream>
#include <vector>

int main() {
    int n;
    std::cin >> n;
    std::vector<int> a(n);
    int sum = 0;
    for (int& num : a) {
        std::cin >> num;
        sum += num;
    }

    if (sum % 2 != 0) {
        std::cout << 0;
        return 0;
    }

    int half = sum / 2;
    int prefix = 0;
    int count = 0;
    for (int i = 0; i < n - 1; i++) {
        prefix += a[i];
        if (prefix == half) {
            count++;
        }
    }

    std::cout << count;

    return 0;
}
