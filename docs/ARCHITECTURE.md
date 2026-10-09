# TrimTitan Architecture

## 1. Overview

TrimTitan is a file-packaging and peer-to-peer transfer application designed to split large files into manageable chunks, compress data, transfer it securely, verify its integrity, and reconstruct the original files.

The project is currently in its early prototype stage. File inspection and basic chunking are implemented. The remaining components will be developed incrementally.

## 2. Design Principles

- **Modular:** Each major operation is handled by a separate component.
- **Reliable:** Transfers should support interruption and resumption.
- **Verifiable:** Received data must be checked before reconstruction.
- **Secure:** Communication and transferred content must be protected against unauthorized access and tampering.
- **Cross-platform:** The core should be portable across supported operating systems.
- **Maintainable:** Use established libraries and clear interfaces instead of implementing cryptographic primitives from scratch.

## 3. High-Level Architecture

The application is divided into the following components:

### 3.1 CLI and User Interface

The CLI provides the initial interface for file inspection and chunking. A graphical interface may be added later for creating rooms, joining transfers, monitoring progress, and managing received packages.

Responsibilities:
- Accept user commands and validate arguments.
- Display progress and errors.
- Start and coordinate core operations.

### 3.2 File Manager

Responsible for identifying input files, tracking metadata, and managing output paths.

Responsibilities:
- Inspect file size and metadata.
- Create a manifest describing package contents.
- Prevent unintended overwriting of files.
- Manage temporary files and cleanup.

### 3.3 Chunking Engine

Splits input files into smaller pieces to support transfer, verification, and resumption.

Responsibilities:
- Split files using a configurable chunk size.
- Preserve chunk ordering and metadata.
- Record chunk sizes and hashes in the manifest.
- Support reconstruction in the correct order.

The current prototype implements basic chunking. Manifest support and reconstruction are planned.

### 3.4 Compression Engine

Compresses package data to reduce storage and transfer requirements.

Planned responsibilities:
- Support Zstandard (Zstd).
- Allow compression settings to be configured.
- Record the selected compression format and settings.
- Report compression progress and errors.

Compression is separate from chunking. The implementation must define whether files are compressed individually or as a complete stream before finalizing the package format.

### 3.5 Integrity Verification

Checks whether package data has been corrupted or altered.

Planned responsibilities:
- Calculate a cryptographic hash for each chunk.
- Store hashes and metadata in the manifest.
- Verify received chunks before reconstruction.
- Reject invalid or incomplete package data.

SHA-256 is the initial candidate for content hashing. Hashes verify integrity but do not, by themselves, prove who created a package.

### 3.6 Secure Transfer Layer

Transfers package chunks between peers.

Planned responsibilities:
- Establish authenticated, encrypted connections.
- Transfer chunks independently where appropriate.
- Track progress and missing chunks.
- Resume interrupted transfers.
- Validate received data before accepting it.

The design should use established secure transport and cryptographic libraries rather than custom encryption.

### 3.7 Private Rooms and Peer Discovery

Provides a way for participants to find and join a transfer session.

Planned responsibilities:
- Create a room and generate a join code.
- Validate room membership.
- Exchange peer connection information.
- Coordinate connections when direct peer-to-peer connectivity is possible.

A room code is an invitation or access mechanism, not an encryption key. Room membership and transport encryption must be handled separately.

A signaling service may be needed to help peers discover one another. Some network configurations may require a relay when direct connections fail.

### 3.8 Reconstruction Engine

Rebuilds the original files from verified package data.

Planned responsibilities:
- Confirm that all required chunks are available.
- Check chunk hashes and ordering.
- Reconstruct the original file layout.
- Write output to a user-selected destination.
- Avoid silently overwriting existing files.

### 3.9 Installer and Package Launcher

An installer may eventually help users install or open received packages.

Before any installation or execution, TrimTitan must verify package integrity and any available publisher signature, display what will be installed, and obtain explicit user approval. Joining a room or possessing a room code must never automatically execute received files.

## 4. Data Flow

The intended packaging flow is:

1. The user selects input files.
2. TrimTitan inspects the files and prepares metadata.
3. The chunking engine divides the data into chunks.
4. The compression engine compresses data according to the chosen package format.
5. TrimTitan generates a manifest containing package metadata and integrity information.
6. The package is prepared for transfer.

The intended receiving flow is:

1. The receiver joins an authorized transfer session.
2. The transfer layer receives available chunks.
3. Each chunk is checked against the manifest.
4. Missing chunks are requested again or resumed after interruption.
5. Complete package data is decompressed as required.
6. The reconstruction engine rebuilds the files.
7. The application reports success only after required verification completes.

The exact ordering of compression and chunking will be finalized with the package format implementation.

## 5. Package Manifest

A future manifest should describe the package in a versioned, machine-readable format.

Expected fields include:
- Manifest format version.
- Package identifier.
- Original file names and relative paths.
- Original file sizes.
- Chunk ordering and sizes.
- Compression algorithm and settings.
- Cryptographic hashes for chunks and reconstructed files.
- Required package metadata.

Manifest parsing must validate all paths and sizes. Extraction must prevent path traversal, such as entries that attempt to write outside the chosen destination directory.

## 6. Error Handling and Recovery

Components should return meaningful errors rather than silently ignoring failures.

The application should account for:
- Missing or inaccessible input files.
- Insufficient disk space.
- Invalid manifests.
- Corrupted chunks.
- Interrupted connections.
- Failed compression or decompression.
- Incomplete transfers.
- Permission errors.
- Unsupported package versions.

Temporary data should be kept separate from completed output. Incomplete transfers should not be presented as successfully reconstructed files.

## 7. Security Boundaries

Security responsibilities are divided between:
- **Access control:** Determines who may join a room.
- **Transport security:** Protects data while it travels between peers.
- **Integrity verification:** Detects corrupted or modified data.
- **Authenticity:** Uses signatures or other appropriate mechanisms to establish package origin.
- **Safe reconstruction:** Prevents unsafe paths and unintended overwrites.
- **Execution safety:** Requires explicit approval before launching or installing received content.

These protections solve different problems and should not be treated as interchangeable.

## 8. Technology Choices

| Area | Initial choice |
|---|---|
| Core application | Rust |
| Command-line interface | Clap |
| Compression | Zstandard (planned) |
| Content hashing | SHA-256 (planned) |
| Graphical interface | Tauri with React and TypeScript (planned) |
| Peer discovery | Signaling service (design pending) |
| Testing | Rust unit and integration tests |
| Automation | GitHub Actions |

Technology choices may be revised as the prototype develops.

## 9. Development Stages

### Stage 1 — Foundation
- Set up the Rust project.
- Implement file inspection.
- Implement basic chunking.
- Add tests and continuous integration.

### Stage 2 — Package Format
- Define the manifest format.
- Add compression and decompression.
- Implement integrity verification.
- Implement reconstruction.

### Stage 3 — Transfer
- Implement peer communication.
- Add private-room membership.
- Add encrypted transport.
- Support transfer resumption.

### Stage 4 — User Experience
- Build the graphical interface.
- Display transfer progress and errors.
- Improve package management.

### Stage 5 — Hardening and Release
- Add security and interoperability tests.
- Test interrupted and corrupted transfers.
- Validate packaging and extraction behavior.
- Document release and installation procedures.

## 10. Current Status

The architecture describes the intended system, not a claim that every component is already implemented.

Currently implemented:
- File inspection.
- Basic file chunking.

Planned:
- Manifest generation.
- Compression and decompression.
- Hash verification.
- Reconstruction.
- Encrypted peer transfer.
- Private rooms and peer discovery.
- Resumable transfers.
- Graphical interface and installer support.
