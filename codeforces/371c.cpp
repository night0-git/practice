#include <algorithm>
#include <iostream>
#include <string>
#include <string_view>

bool can_make(long long hamburgers, int b, int s, int c, int nb, int ns, int nc,
              int pb, int ps, int pc, long long r) {
    long long need_b = std::max(0LL, hamburgers * b - nb);
    long long need_s = std::max(0LL, hamburgers * s - ns);
    long long need_c = std::max(0LL, hamburgers * c - nc);
    return (r >= pb * need_b + ps * need_s + pc * need_c);
}

long long max_hamburgers(std::string_view recipe, int nb, int ns, int nc,
                         int pb, int ps, int pc, long long r) {
    // Count of each ingredient in the recipe.
    int b = 0, s = 0, c = 0;
    for (char ch : recipe) {
        switch (ch) {
        case 'B':
            b++;
            break;
        case 'S':
            s++;
            break;
        case 'C':
            c++;
        }
    }

    long long lo = 0;
    // Pick a safe sensible high instead of LLONG_MAX, avoiding overflow.
    long long hi = r + std::max({nb, ns, nc});
    while (lo < hi) {
        // Pick the high mid because lo = m.
        long long m = lo + (hi - lo + 1) / 2;
        if (can_make(m, b, s, c, nb, ns, nc, pb, ps, pc, r)) {
            lo = m;
        } else {
            hi = m - 1;
        }
    }

    return lo;
}

int main() {
    std::string recipe = "";
    int nb, ns, nc;
    int pb, ps, pc;
    long long r;

    std::cin >> recipe;

    std::cin >> nb >> ns >> nc >> pb >> ps >> pc >> r;

    long long count = max_hamburgers(recipe, nb, ns, nc, pb, ps, pc, r);
    std::cout << count;

    return 0;
}
