#pragma once

#include <filesystem>
#include <string>

using namespace std;

namespace trimtitan {

using Sha256 = string;

// Returns a file's SHA-256 hash.
Sha256 sha256_file(const filesystem::path& path);

// Returns a string's SHA-256 hash.
Sha256 sha256_string(const string& data);

}
