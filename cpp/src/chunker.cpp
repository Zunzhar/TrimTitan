#include "trimtitan/chunker.h"

#include <fstream>
#include <iomanip>
#include <sstream>
#include <stdexcept>

using namespace std;

namespace trimtitan {

// Splits a file without loading it all into memory.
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
    if (!filesystem::exists(chunk.path)) {
        return false;
    }

    if (!filesystem::is_regular_file(chunk.path)) {
        return false;
    }

    if (filesystem::file_size(chunk.path) != chunk.size) {
        return false;
    }

    return sha256_file(chunk.path) == chunk.hash;
}

}
