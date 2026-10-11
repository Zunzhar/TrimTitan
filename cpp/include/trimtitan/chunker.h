#pragma once

#include "trimtitan/hasher.h"

#include <cstddef>
#include <cstdint>
#include <filesystem>
#include <vector>

using namespace std;

namespace trimtitan {

struct ChunkInfo {
    filesystem::path path;
    uintmax_t size;
    Sha256 hash;
};

// Stores a chunk's path, size, and hash.
vector<ChunkInfo> split_file(
    const filesystem::path& input,
    const filesystem::path& output_dir,
    size_t chunk_size
);

// Checks a chunk's size and hash.
bool verify_chunk(const ChunkInfo& chunk);

void save_manifest(
    const filesystem::path& original_file,
    const vector<ChunkInfo>& chunks,
    const filesystem::path& manifest_path
);

void reconstruct_file(
    const filesystem::path& manifest_path,
    const filesystem::path& output_file
);

}
