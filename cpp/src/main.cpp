#include "trimtitan/chunker.h"

#include <iostream>
#include <stdexcept>
#include <string>

using namespace std;
using namespace trimtitan;

// Handles TrimTitan commands.
int main(int argc, char* argv[]) {
    try {
        if (argc < 2) {
            cout << "TrimTitan - File Packaging Tool\n\n"
                 << "Commands:\n"
                 << "  inspect <file>\n"
                 << "  chunk <file> <output_dir> <chunk_size_kb>\n";
            return 0;
        }

        string command = argv[1];

        if (command == "inspect") {
            if (argc != 3) {
                throw invalid_argument("Usage: trimtitan inspect <file>");
            }

            filesystem::path file = argv[2];

            if (!filesystem::is_regular_file(file)) {
                throw runtime_error(
                    "File does not exist or is not a regular file"
                );
            }

            cout << "File: " << file.filename().string() << '\n'
                 << "Size: " << filesystem::file_size(file) << " bytes\n"
                 << "SHA-256: " << sha256_file(file) << '\n';

            return 0;
        }

        if (command == "chunk") {
            if (argc != 5) {
                throw invalid_argument(
                    "Usage: trimtitan chunk <file> <output_dir> <chunk_size_kb>"
                );
            }

            size_t chunk_size_kb = stoull(argv[4]);

            if (chunk_size_kb == 0 ||
                chunk_size_kb > static_cast<size_t>(-1) / 1024) {
                throw invalid_argument("Invalid chunk size");
            }

            auto chunks = split_file(
                argv[2],
                argv[3],
                chunk_size_kb * 1024
            );

            for (const auto& chunk : chunks) {
                cout << chunk.path.filename().string()
                     << " | " << chunk.size << " bytes"
                     << " | SHA-256: " << chunk.hash << '\n';
            }

            cout << "Created " << chunks.size() << " chunks.\n";
            return 0;
        }

        throw invalid_argument("Unknown command: " + command);
    } catch (const exception& e) {
        cerr << "Error: " << e.what() << '\n';
        return 1;
    }
}
