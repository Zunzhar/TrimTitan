
#include "trimtitan/chunker.h"

#include <fstream>
#include <iomanip>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <string>

using namespace std;

namespace trimtitan {

// Splits a file into chunks without loading it all into memory.
vector<ChunkInfo> split_file(
    const filesystem::path& input,
    const filesystem::path& output_dir,
    size_t chunk_size
) {
    if (chunk_size == 0) {
        throw invalid_argument("Chunk size must be greater than zero");
    }

    ifstream source(input, ios::binary);

    if (!source) {
        throw runtime_error("Cannot open input file: " + input.string());
    }

    filesystem::create_directories(output_dir);

    vector<ChunkInfo> chunks;
    vector<char> buffer(chunk_size);
    size_t index = 0;

    while (source) {
        source.read(buffer.data(), static_cast<streamsize>(buffer.size()));
        streamsize count = source.gcount();

        if (count <= 0) {
            break;
        }

        ostringstream name;
        name << "chunk_" << setfill('0') << setw(6) << index++ << ".bin";

        filesystem::path chunk_path = output_dir / name.str();
        ofstream output(chunk_path, ios::binary | ios::trunc);

        if (!output) {
            throw runtime_error("Cannot create chunk: " + chunk_path.string());
        }

        output.write(buffer.data(), count);
        output.close();

        if (!output) {
            throw runtime_error("Failed to write chunk: " + chunk_path.string());
        }

        chunks.push_back({
            chunk_path,
            static_cast<uintmax_t>(count),
            sha256_file(chunk_path)
        });
    }

    if (!source.eof()) {
        throw runtime_error("Failed to read input file");
    }

    return chunks;
}

// Rejects missing, resized, or modified chunks.
bool verify_chunk(const ChunkInfo& chunk) {
    if (!filesystem::exists(chunk.path) ||
        !filesystem::is_regular_file(chunk.path)) {
        return false;
    }

    if (filesystem::file_size(chunk.path) != chunk.size) {
        return false;
    }

    return sha256_file(chunk.path) == chunk.hash;
}

// Saves chunk paths, sizes, and hashes in a manifest.
void save_manifest(
    const filesystem::path& original_file,
    const vector<ChunkInfo>& chunks,
    const filesystem::path& manifest_path
) {
    filesystem::path parent = manifest_path.parent_path();

    if (!parent.empty()) {
        filesystem::create_directories(parent);
    }

    ofstream manifest(manifest_path, ios::trunc);

    if (!manifest) {
        throw runtime_error("Cannot create manifest: " + manifest_path.string());
    }

    manifest << "TRIMTITAN_MANIFEST_V1\n";
    manifest << filesystem::absolute(original_file).filename().string() << '\n';
    manifest << chunks.size() << '\n';

    filesystem::path manifest_dir = filesystem::absolute(
        parent.empty() ? filesystem::current_path() : parent
    );

    for (const auto& chunk : chunks) {
        filesystem::path relative_path = filesystem::relative(
            filesystem::absolute(chunk.path),
            manifest_dir
        );

        manifest << relative_path.generic_string() << '\n';
        manifest << chunk.size << '\n';
        manifest << chunk.hash << '\n';
    }

    manifest.close();

    if (!manifest) {
        throw runtime_error("Failed to write manifest");
    }
}

// Rebuilds a file after verifying every chunk.
void reconstruct_file(
    const filesystem::path& manifest_path,
    const filesystem::path& output_file
) {
    ifstream manifest(manifest_path);

    if (!manifest) {
        throw runtime_error("Cannot open manifest: " + manifest_path.string());
    }

    string magic;
    string original_name;
    size_t chunk_count = 0;

    if (!getline(manifest, magic) || magic != "TRIMTITAN_MANIFEST_V1") {
        throw runtime_error("Invalid manifest format");
    }

    if (!getline(manifest, original_name) ||
        !(manifest >> chunk_count) ||
        chunk_count > 1000000) {
        throw runtime_error("Invalid manifest metadata");
    }

    manifest.ignore(numeric_limits<streamsize>::max(), '\n');

    filesystem::path manifest_dir =
        filesystem::absolute(manifest_path).parent_path();

    vector<ChunkInfo> chunks;
    chunks.reserve(chunk_count);

    // Read each chunk entry from the manifest.
    for (size_t i = 0; i < chunk_count; ++i) {
        string path;
        string hash;
        uintmax_t size = 0;

        if (!getline(manifest, path) ||
            !(manifest >> size)) {
            throw runtime_error("Incomplete manifest entry");
        }

        manifest.ignore(numeric_limits<streamsize>::max(), '\n');

        if (!getline(manifest, hash) || hash.size() != 64) {
            throw runtime_error("Invalid chunk hash in manifest");
        }

        filesystem::path chunk_path(path);

        if (chunk_path.is_relative()) {
            chunk_path = manifest_dir / chunk_path;
        }

        chunks.push_back({
            chunk_path.lexically_normal(),
            size,
            hash
        });
    }

    // Verify all chunks before creating the output file.
    for (const auto& chunk : chunks) {
        if (!verify_chunk(chunk)) {
            throw runtime_error("Chunk missing or corrupted: " +
                                chunk.path.string());
        }
    }

    filesystem::path parent = output_file.parent_path();

    if (!parent.empty()) {
        filesystem::create_directories(parent);
    }

    filesystem::path temporary = output_file;
    temporary += ".tmp";

    try {
        ofstream output(temporary, ios::binary | ios::trunc);

        if (!output) {
            throw runtime_error("Cannot create output file");
        }

        // Append each verified chunk in manifest order.
        for (const auto& chunk : chunks) {
            ifstream input(chunk.path, ios::binary);

            if (!input) {
                throw runtime_error("Cannot reopen chunk: " + chunk.path.string());
            }

            output << input.rdbuf();

            if (input.bad()) {
                throw runtime_error("Failed to read chunk: " + chunk.path.string());
            }

            if (!output) {
                throw runtime_error("Failed to write reconstructed file");
            }
        }

        output.close();

        if (!output) {
            throw runtime_error("Failed to finalize reconstructed file");
        }

        // Replace the destination only after reconstruction succeeds.
        if (filesystem::exists(output_file)) {
            filesystem::remove(output_file);
        }

        filesystem::rename(temporary, output_file);
    } catch (...) {
        filesystem::remove(temporary);
        throw;
    }
}

} 
