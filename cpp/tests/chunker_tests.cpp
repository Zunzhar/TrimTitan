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
        // Create a clean directory for testing.
        fs::remove_all(test_dir);
        fs::create_directories(test_dir);

        fs::path input = test_dir / "sample.bin";
        fs::path chunks_dir = test_dir / "package" / "sample_chunks";
        fs::path manifest = test_dir / "package" / "sample.manifest";
        fs::path restored = test_dir / "restored.bin";

        // Create a sample file for testing.
        {
            ofstream file(input, ios::binary);
            file << "Hello TrimTitan! This is a chunking test.";
        }

        // Split the file into chunks of ten bytes.
        auto chunks = split_file(input, chunks_dir, 10);

        if (chunks.size() != 5) {
            throw runtime_error("Unexpected number of chunks");
        }

        // Verify that every chunk has the correct size and hash.
        for (const auto& chunk : chunks) {
            if (!verify_chunk(chunk)) {
                throw runtime_error("Chunk verification failed");
            }
        }

        // Save the manifest and reconstruct the original file.
        save_manifest(input, chunks, manifest);
        reconstruct_file(manifest, restored);

        // Compare hashes to confirm successful reconstruction.
        if (sha256_file(input) != sha256_file(restored)) {
            throw runtime_error("Reconstructed file differs from original");
        }

        // Copy the package to a different directory.
        fs::path moved_package = test_dir / "moved_package";
        fs::copy(
            manifest.parent_path(),
            moved_package,
            fs::copy_options::recursive
        );

        fs::path moved_manifest = moved_package / manifest.filename();
        fs::path moved_restored = test_dir / "moved_restored.bin";

        // Verify that the moved package can reconstruct the file.
        reconstruct_file(moved_manifest, moved_restored);

        if (sha256_file(input) != sha256_file(moved_restored)) {
            throw runtime_error("Portable reconstruction failed");
        }

        // Corrupt the first chunk by appending extra data.
        {
            ofstream file(chunks[0].path, ios::binary | ios::app);
            file << "corruption";
        }

        if (verify_chunk(chunks[0])) {
            throw runtime_error("Corrupted chunk was accepted");
        }

        // Confirm that reconstruction rejects corrupted chunks.
        bool rejected_corruption = false;

        try {
            reconstruct_file(manifest, test_dir / "invalid_output.bin");
        } catch (const exception&) {
            rejected_corruption = true;
        }

        if (!rejected_corruption) {
            throw runtime_error("Reconstruction accepted a corrupted chunk");
        }

        // Create an empty file to test zero-byte input.
        fs::path empty_input = test_dir / "empty.bin";
        fs::path empty_chunks = test_dir / "empty_chunks";

        {
            ofstream file(empty_input, ios::binary);
        }

        // Confirm that an empty file produces no chunks.
        auto empty_result = split_file(empty_input, empty_chunks, 10);

        if (!empty_result.empty()) {
            throw runtime_error("Empty file should produce zero chunks");
        }

        // Remove test files after all checks pass.
        fs::remove_all(test_dir);
        cout << "All tests passed.\n";
        return 0;
    } catch (const exception& e) {
        // Report the error and clean up the test directory.
        cerr << "Test failed: " << e.what() << '\n';
        fs::remove_all(test_dir);
        return 1;
    }
}
