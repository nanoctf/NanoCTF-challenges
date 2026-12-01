
#include <iostream>
#include <string>
#include <cstdint>

static constexpr uint8_t encoded[] = {
    52, 0, 6, 0, 53, 41, 194, 240,
    241, 246, 213, 215, 193, 219,
    227, 171, 191, 191, 172, 186,
    148, 144
};

static constexpr size_t coupon_length = sizeof(encoded);

bool validate_coupon(const std::string& coupon) {
    if (coupon.size() != coupon_length)
        return false;

    for (size_t i = 0; i < coupon_length; ++i) {
        uint8_t key = static_cast<uint8_t>(0x5A + i * 7);
        uint8_t transformed =
            static_cast<uint8_t>(coupon[i]) ^ key;

        if (transformed != encoded[i])
            return false;
    }

    return true;
}

int main() {
    std::string coupon;

    std::cout << "================================\n";
    std::cout << "       COUPON REDEMPTION\n";
    std::cout << "================================\n";
    std::cout << "Enter your coupon code: ";

    std::getline(std::cin, coupon);

    std::cout << "\nChecking coupon...\n";

    if (validate_coupon(coupon)) {
        std::cout << "[+] Coupon accepted!\n";
        std::cout << "[+] Discount successfully redeemed.\n";
    } else {
        std::cout << "[-] Invalid coupon code.\n";
    }

    return 0;
}