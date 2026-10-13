
#pragma once

#include <filesystem>

using namespace std;

namespace trimtitan {

// Compresses a file using zlib.
void compress_file(
    const filesystem::path& input,
    const filesystem::path& output
);

// Decompresses a zlib-compressed file.
void decompress_file(
    const filesystem::path& input,
    const filesystem::path& output
);

}
