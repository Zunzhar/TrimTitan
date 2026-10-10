
#include "trimtitan/chunker.h"

#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>

using namespace std;
using namespace trimtitan;

namespace fs = filesystem;

int main() {
    fs::path test_dir = fs::temp_directory_path() / "trimtitan_tests";

    try {
        fs::remove_all(test_dir);
        fs::create_directories(test_dir);

        fs::path input = test_dir / "sample.bin";
        fs::path output_dir = test_dir / "chunks";

        {
            ofstream file(input, ios::binary);
            file << "Hello TrimTitan! This is a chunking test.";
        }

        auto chunks = split_file(input, output_dir, 10);

        if (chunks.size() != 5) {
            throw runtime_error("Unexpected number of chunks");
        }

        for (const auto& chunk : chunks) {
            if (!verify_chunk(chunk)) {
                throw runtime_error("Chunk verification failed");
            }
        }

        {
            ofstream file(chunks[0].path, ios::binary | ios::app);
            file << "corruption";
        }

        if (verify_chunk(chunks[0])) {
            throw runtime_error("Corrupted chunk was accepted");
        }

        fs::remove_all(test_dir);
        cout << "All tests passed.\n";
        return 0;
    } catch (const exception& e) {
        cerr << "Test failed: " << e.what() << '\n';
        fs::remove_all(test_dir);
        return 1;
    }
}
