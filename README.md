# TrimTitan

**TrimTitan** is a large-file packaging and peer-to-peer transfer project designed to make distributing large files more efficient, secure, and reliable.

The project aims to combine chunk-based packaging, compression, encrypted communication, resumable transfers, and integrity verification into one streamlined application.

> **Project status:** Early prototype. Basic file inspection and chunking are implemented. Compression, encryption, private rooms, peer-to-peer networking, reconstruction, and installer integration are planned.

## Problem Statement

Transferring large files can consume significant bandwidth and storage, while interrupted transfers may require users to restart the process. Traditional workflows can also make it difficult to verify file integrity and securely distribute installation packages.

TrimTitan aims to address these challenges by dividing files into manageable chunks, compressing eligible data, transferring chunks through authorized peer-to-peer sessions, and verifying received content before reconstruction.

## Key Features

### Currently Implemented
- File metadata inspection.
- Streaming file chunking into numbered `.bin` files.
- Basic automated unit tests.
- Initial GitHub Actions CI workflow.

### Planned Features
- Zstandard compression and decompression.
- Versioned package manifests.
- SHA-256 chunk integrity verification.
- Authenticated encryption and secure key management.
- Private rooms with expiring access codes.
- Peer-to-peer file transfer with relay fallback.
- Resumable transfers.
- Package reconstruction and safe extraction.
- Desktop application with transfer progress monitoring.
- Verified, user-approved installation workflows.

## Technology Stack

| Component | Technology |
|---|---|
| Core engine | Rust |
| Command-line interface | Clap |
| Compression | Zstandard (planned) |
| Integrity verification | SHA-256 (planned) |
| Desktop interface | Tauri, React, TypeScript (planned) |
| Signaling service | Rust or Go (planned) |
| CI/CD | GitHub Actions |
| Version control | Git and GitHub |

## Getting Started

### Prerequisites
- Rust stable
- Cargo
- Git
- Visual Studio Code (optional)

Install Rust from: https://www.rust-lang.org/tools/install

### Build the Project

```powershell
cargo check
```

### Run Tests

```powershell
cargo test
```

### Inspect a File

```powershell
cargo run -- inspect .\sample.txt
```

### Split a File into Chunks

```powershell
cargo run -- chunk .\sample.txt .\chunks 64
```

The final argument specifies the chunk size in MiB. The output directory must not already exist.

**Note:** The current chunking command creates raw binary chunks. It does not yet compress or encrypt them.

## Project Structure

```text
TrimTitan/
├── .github/
│   └── workflows/
│       └── ci.yml
├── docs/
├── src/
│   ├── chunker.rs
│   ├── cli.rs
│   ├── error.rs
│   ├── lib.rs
│   └── main.rs
├── .gitignore
├── Cargo.toml
└── README.md
```

## Development Roadmap

- [x] Initial Rust project setup
- [x] Basic file chunking
- [x] Initial unit tests
- [ ] File reconstruction
- [ ] Package manifest and integrity verification
- [ ] Compression and decompression
- [ ] Encryption and key management
- [ ] Private-room creation and authorization
- [ ] Peer-to-peer transfer and resume support
- [ ] Desktop application
- [ ] Secure extraction and installation
- [ ] Large-file performance testing
- [ ] Production deployment and signed releases

## Security Principles

- Use established cryptographic libraries instead of custom encryption.
- Never use a short room code directly as an encryption key.
- Verify package integrity before reconstruction and installation.
- Validate file paths to prevent unsafe extraction.
- Require explicit user approval before launching an installer.
- Never commit passwords, private keys, or production credentials.

## Contributing

1. Create a feature branch.
2. Make a focused change.
3. Add or update tests.
4. Run formatting, linting, and automated tests.
5. Submit a pull request describing the change.

## License

This project currently includes an MIT license. Review the license and third-party dependency terms before distributing a production release.