#include "trimtitan/hasher.h"

#include <array>
#include <fstream>
#include <iomanip>
#include <memory>
#include <sstream>
#include <stdexcept>

#include <openssl/evp.h>

using namespace std;

namespace trimtitan {

// Converts hash bytes to hexadecimal.
static string to_hex(const unsigned char* bytes, unsigned int length) {
    ostringstream result;
    result << hex << setfill('0');

    for (unsigned int i = 0; i < length; ++i) {
        result << setw(2) << static_cast<unsigned int>(bytes[i]);
    }

    return result.str();
}

// Hashes a file in small blocks.
Sha256 sha256_file(const filesystem::path& path) {
    ifstream input(path, ios::binary);

    if (!input) {
        throw runtime_error("Cannot open file: " + path.string());
    }

    using ContextPtr =
        unique_ptr<EVP_MD_CTX, decltype(&EVP_MD_CTX_free)>;

    ContextPtr context(EVP_MD_CTX_new(), EVP_MD_CTX_free);

    if (!context) {
        throw runtime_error("Cannot create SHA-256 context");
    }

    if (EVP_DigestInit_ex(context.get(), EVP_sha256(), nullptr) != 1) {
        throw runtime_error("SHA-256 initialization failed");
    }

    array<char, 64 * 1024> buffer{};

    while (input) {
        input.read(buffer.data(), static_cast<streamsize>(buffer.size()));
        streamsize count = input.gcount();

        if (count > 0 &&
            EVP_DigestUpdate(context.get(), buffer.data(),
                             static_cast<size_t>(count)) != 1) {
            throw runtime_error("SHA-256 update failed");
        }
    }

    if (!input.eof()) {
        throw runtime_error("File read failed");
    }

    array<unsigned char, EVP_MAX_MD_SIZE> digest{};
    unsigned int length = 0;

    if (EVP_DigestFinal_ex(context.get(), digest.data(), &length) != 1) {
        throw runtime_error("SHA-256 finalization failed");
    }

    return to_hex(digest.data(), length);
}

// Hashes data already in memory.
Sha256 sha256_string(const string& data) {
    array<unsigned char, EVP_MAX_MD_SIZE> digest{};
    unsigned int length = 0;

    if (EVP_Digest(data.data(), data.size(), digest.data(), &length,
                   EVP_sha256(), nullptr) != 1) {
        throw runtime_error("SHA-256 calculation failed");
    }

    return to_hex(digest.data(), length);
}

}
