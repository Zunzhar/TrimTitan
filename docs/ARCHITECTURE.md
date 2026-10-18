
# TrimTitan Architecture

## 1. Overview

TrimTitan is a Windows desktop application designed to reduce file transfer size through compression and chunk-based processing, while preserving file integrity.

The current prototype combines a C++ processing engine with a Python Tkinter graphical user interface (GUI). It supports local file and folder packaging, compression, integrity verification, and reconstruction.

The long-term goal is to evolve TrimTitan into a secure, peer-to-peer file transfer application.

## 2. Current Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Core engine | C++ | File processing and transfer-related operations |
| GUI | Python and Tkinter | Desktop interface |
| Build system | CMake | Configure and build the C++ engine |
| Compression | zlib | Compress and decompress data |
| Hashing | OpenSSL EVP SHA-256 | Verify data integrity |
| Packaging | PyInstaller | Package the GUI as a Windows application |
| Installer | Inno Setup | Build a Windows installer |
| Version control | Git and GitHub | Source code management |

## 3. High-Level Architecture

```text
+--------------------------------------+
|          Windows Desktop App         |
|                                      |
|  +--------------------------------+  |
|  |      Python Tkinter GUI        |  |
|  |                                |  |
|  |  Send Files / Receive Files    |  |
|  |  Progress / Activity Log       |  |
|  +---------------+----------------+  |
|                  |                   |
|                  | CLI subprocess    |
|                  v                   |
|  +--------------------------------+  |
|  |        C++ Core Engine          |  |
|  |                                |  |
|  |  File Inspection               |  |
|  |  Chunking and Metadata         |  |
|  |  SHA-256 Integrity Checks      |  |
|  |  Compression / Decompression   |  |
|  |  Packaging / Reconstruction    |  |
|  +---------------+----------------+  |
|                  |                   |
|                  v                   |
|       Local Files and Packages       |
+--------------------------------------+
```

The GUI invokes the C++ engine through command-line subprocesses. The engine performs the underlying processing and returns results or errors to the GUI.

## 4. Core Engine

The C++ engine is responsible for processing files and providing the operations used by the desktop interface.

### 4.1 File Inspection

The inspection functionality examines input files and provides information used by subsequent processing operations.

### 4.2 Chunking

The chunking module divides file data into smaller pieces and supports the generation and handling of chunk metadata.

Chunking provides a foundation for future resumable and distributed transfer capabilities. Chunking alone does not mean network transfer or transfer resumption is implemented.

### 4.3 Integrity Verification

TrimTitan uses OpenSSL EVP with SHA-256 hashing to calculate data hashes.

Hashes can be used to verify that reconstructed data matches the original data and to detect corruption or unexpected changes.

### 4.4 Compression

The compression module uses zlib to compress and decompress data through streaming operations.

The purpose is to reduce the size of supported data payloads while allowing the original data to be recovered.

Actual compression savings depend on the file contents. Already-compressed files may not become significantly smaller.

### 4.5 Reconstruction

The reconstruction functionality combines processed data and metadata to recreate the original file.

Integrity checks help reject corrupted or inconsistent data rather than silently treating it as a successful reconstruction.

## 5. Graphical User Interface

The GUI is implemented in Python using Tkinter.

The current interface includes:

- **Send:** Select files or folders for local packaging and processing.
- **Receive:** Select a package or processed data for restoration.
- **Progress reporting:** Display processing progress where supported.
- **Activity log:** Show processing steps and results.
- **Error handling:** Report failed operations rather than displaying success for a failed engine command.
- **Completion feedback:** Notify the user when an operation succeeds.

The GUI launches the C++ executable as a separate process. It should check the process exit status and handle errors appropriately.

## 6. File and Folder Processing

TrimTitan supports local processing workflows for files and folders.

For folders, the application can package the folder contents for processing and restoration. ZIP-based packaging may be used to represent folder contents as a single payload.

A typical local workflow is:

1. Select a file or folder in the GUI.
2. Invoke the appropriate C++ engine operation.
3. Process the input using the supported chunking, hashing, packaging, or compression functionality.
4. Store the resulting package or processed data locally.
5. Select the result in the Receive workflow.
6. Reconstruct or decompress the data as appropriate.
7. Verify the output and report the result to the user.

The exact operations available depend on the current engine commands and GUI implementation.

## 7. Windows Build and Distribution

The project uses CMake to build the C++ engine.

The Python GUI can be packaged with PyInstaller in onedir mode, producing an executable and its supporting runtime files.

Inno Setup is used to create a Windows installer that installs the GUI, engine, and required runtime dependencies.

A typical project layout is:

```text
TrimTitan/
├── CMakeLists.txt
├── TrimTitan.iss
├── TrimTitanGUI.spec
├── ARCHITECTURE.md
├── cpp/
│   ├── include/
│   │   └── trimtitan/
│   │       ├── chunker.h
│   │       ├── hasher.h
│   │       └── compressor.h
│   └── src/
│       ├── main.cpp
│       ├── chunker.cpp
│       ├── hasher.cpp
│       └── compressor.cpp
├── frontend/
│   └── gui.py
├── build/
├── dist/
└── package/
```

Generated build and distribution directories should generally not be committed unless the repository intentionally tracks release artifacts.

## 8. Security and Reliability Considerations

The current prototype focuses on local processing and data integrity.

Important considerations include:

- Verify input and output paths before processing.
- Handle missing files, invalid packages, and failed subprocesses.
- Avoid reporting success when an operation fails.
- Check integrity before accepting reconstructed output.
- Keep third-party runtime dependencies available in packaged builds.
- Test the installer on a clean Windows environment before public release.

**SHA-256 hashing is an integrity mechanism, not encryption.** The current use of hashing and compression does not by itself provide encrypted or authenticated network transfers.

## 9. Current Capabilities and Future Work

### Implemented in the current prototype

- C++ command-line processing engine.
- File inspection and chunking.
- Chunk metadata and reconstruction functionality.
- SHA-256 hashing using OpenSSL EVP.
- Compression and decompression using zlib.
- Python Tkinter desktop GUI.
- Local file and folder workflows.
- Windows executable packaging and installer configuration.

### Planned future capabilities

The following are future goals and should not be considered implemented until they are developed and tested:

- Peer-to-peer file transfer between devices.
- Private rooms or pairing sessions.
- Authenticated and encrypted network communication.
- Resumable transfers across interrupted connections.
- More advanced transfer optimization and performance measurement.
- Improved cross-device workflows and distribution.

## 10. Development Roadmap

### Phase 1 — Core Processing

- Stabilize the C++ engine.
- Test compression and decompression.
- Validate chunk reconstruction and integrity checks.
- Improve error reporting.

### Phase 2 — Desktop Experience

- Refine the Send and Receive workflows.
- Improve progress reporting and user feedback.
- Test file and folder edge cases.
- Verify consistent GUI-to-engine behavior.

### Phase 3 — Windows Distribution

- Build the GUI and C++ engine reproducibly.
- Bundle all required runtime dependencies.
- Test installation, launch, and uninstallation.
- Verify the packaged application on a clean Windows machine.

### Phase 4 — Network Transfer

- Design a peer-to-peer communication protocol.
- Add device discovery or pairing.
- Implement authenticated and encrypted communication.
- Add resumable transfers and transfer-state management.
- Test network failures, security boundaries, and recovery.

## 11. Conclusion

TrimTitan currently provides a Windows desktop prototype that combines a C++ file-processing engine with a Python GUI. Its core capabilities include chunking, SHA-256 integrity checks, compression, decompression, and local file or folder workflows.

The architecture separates the user interface from the processing engine, creating a foundation for future development. Peer-to-peer networking, secure sessions, and resumable transfers remain future milestones rather than claims about the current release.
