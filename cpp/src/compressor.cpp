
#include "trimtitan/compressor.h"

#include <array>
#include <fstream>
#include <stdexcept>
#include <zlib.h>

using namespace std;

namespace trimtitan {

// Compresses a file in blocks to limit memory usage.
void compress_file(
    const filesystem::path& input,
    const filesystem::path& output
) {
    ifstream source(input, ios::binary);

    if (!source) {
        throw runtime_error("Cannot open input file: " + input.string());
    }

    ofstream destination(output, ios::binary | ios::trunc);

    if (!destination) {
        throw runtime_error("Cannot create output file: " + output.string());
    }

    z_stream stream{};
    if (deflateInit(&stream, Z_BEST_COMPRESSION) != Z_OK) {
        throw runtime_error("Failed to initialize compressor");
    }

    array<unsigned char, 65536> in_buffer{};
    array<unsigned char, 65536> out_buffer{};

    int result = Z_OK;

    try {
        do {
            source.read(
                reinterpret_cast<char*>(in_buffer.data()),
                static_cast<streamsize>(in_buffer.size())
            );

            stream.avail_in = static_cast<uInt>(source.gcount());
            stream.next_in = in_buffer.data();

            int flush = source.eof() ? Z_FINISH : Z_NO_FLUSH;

            do {
                stream.avail_out = static_cast<uInt>(out_buffer.size());
                stream.next_out = out_buffer.data();

                result = deflate(&stream, flush);

                if (result != Z_OK && result != Z_STREAM_END) {
                    throw runtime_error("Compression failed");
                }

                size_t written = out_buffer.size() - stream.avail_out;
                destination.write(
                    reinterpret_cast<const char*>(out_buffer.data()),
                    static_cast<streamsize>(written)
                );

                if (!destination) {
                    throw runtime_error("Failed to write compressed data");
                }
            } while (stream.avail_out == 0);

        } while (result != Z_STREAM_END);

        if (source.bad()) {
            throw runtime_error("Failed to read input file");
        }

        deflateEnd(&stream);
    } catch (...) {
        deflateEnd(&stream);
        throw;
    }

    destination.close();

    if (!destination) {
        throw runtime_error("Failed to finalize compressed file");
    }
}

// Decompresses a zlib file in blocks.
void decompress_file(
    const filesystem::path& input,
    const filesystem::path& output
) {
    ifstream source(input, ios::binary);

    if (!source) {
        throw runtime_error("Cannot open compressed file: " + input.string());
    }

    ofstream destination(output, ios::binary | ios::trunc);

    if (!destination) {
        throw runtime_error("Cannot create output file: " + output.string());
    }

    z_stream stream{};
    if (inflateInit(&stream) != Z_OK) {
        throw runtime_error("Failed to initialize decompressor");
    }

    array<unsigned char, 65536> in_buffer{};
    array<unsigned char, 65536> out_buffer{};

    int result = Z_OK;

    try {
        while (result != Z_STREAM_END) {
            if (stream.avail_in == 0) {
                source.read(
                    reinterpret_cast<char*>(in_buffer.data()),
                    static_cast<streamsize>(in_buffer.size())
                );

                stream.avail_in = static_cast<uInt>(source.gcount());
                stream.next_in = in_buffer.data();

                if (stream.avail_in == 0) {
                    throw runtime_error("Compressed file ended unexpectedly");
                }
            }

            stream.avail_out = static_cast<uInt>(out_buffer.size());
            stream.next_out = out_buffer.data();

            result = inflate(&stream, Z_NO_FLUSH);

            if (result != Z_OK && result != Z_STREAM_END) {
                throw runtime_error("Invalid or corrupted compressed data");
            }

            size_t written = out_buffer.size() - stream.avail_out;

            destination.write(
                reinterpret_cast<const char*>(out_buffer.data()),
                static_cast<streamsize>(written)
            );

            if (!destination) {
                throw runtime_error("Failed to write decompressed data");
            }
        }

        inflateEnd(&stream);
    } catch (...) {
        inflateEnd(&stream);
        throw;
    }

    destination.close();

    if (!destination) {
        throw runtime_error("Failed to finalize decompressed file");
    }
}

}
