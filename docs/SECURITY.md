# TrimTitan Security Policy

## 1. Purpose

TrimTitan is designed to package large files and transfer them between authorized peers. Security must protect transferred data, verify package integrity, and prevent unsafe file operations.

The project is currently in an early prototype stage. The security measures described below include planned protections that may not yet be implemented.

## 2. Security Principles

- Use established cryptographic libraries and protocols.
- Never invent custom encryption algorithms.
- Keep room access control separate from encryption.
- Verify received data before reconstructing files.
- Treat received files and manifests as untrusted input.
- Never execute received content automatically.
- Fail safely when validation or verification fails.

## 3. Encryption and Key Management

Future network transfers should use an established secure transport protocol, such as TLS 1.3 or an appropriately configured secure peer-to-peer transport.

Requirements:
- Encrypt data in transit.
- Authenticate peers where the protocol and threat model require it.
- Use secure, established methods for session-key establishment.
- Never use a room code directly as an encryption key.
- Never hard-code secret keys or credentials in source code.
- Avoid logging secrets, private keys, or sensitive session material.

Room codes are used to help control access to a transfer session. They do not, by themselves, prove a peer's identity or guarantee that communication is encrypted.

## 4. Integrity and Authenticity

TrimTitan should use cryptographic hashes, initially planned to be SHA-256, to detect accidental corruption and unauthorized modification of package data.

Requirements:
- Calculate and record chunk hashes in the package manifest.
- Verify chunks after receiving them.
- Reject chunks that do not match their expected hashes.
- Verify reconstructed files before reporting completion.

A hash alone does not establish who created a package. Publisher authenticity should be addressed separately through digital signatures or another appropriate authentication mechanism.

## 5. Safe File Handling

All package metadata and received content must be treated as untrusted.

Requirements:
- Reject paths that escape the selected output directory.
- Validate file names, relative paths, sizes, and chunk counts.
- Prevent path traversal attacks.
- Avoid silently overwriting existing files.
- Handle symbolic links and platform-specific path behavior carefully.
- Avoid trusting file extensions as proof that a file is safe.
- Keep incomplete output separate from completed files.

The application should fail safely when package metadata is malformed or inconsistent.

## 6. Installation and Execution

Receiving a package must not automatically execute it.

Before installation or execution, TrimTitan should:
1. Verify package integrity.
2. Verify available publisher signatures.
3. Show the user what will be installed or launched.
4. Obtain explicit user approval.
5. Clearly report verification failures.

A valid hash confirms that data matches an expected value; it does not prove that the content is harmless.

## 7. Private Rooms and Peer Access

Private rooms should use unpredictable join codes and appropriate access controls.

Requirements:
- Generate codes using a cryptographically secure random-number generator.
- Avoid exposing room codes in logs or public output.
- Provide a way to end a room or revoke access.
- Limit repeated invalid join attempts where appropriate.
- Avoid treating knowledge of a room code as sufficient proof of peer identity.
- Use authenticated and encrypted connections for transfers.

Room-code expiration, membership limits, and additional authentication may be added as the design develops.

## 8. Resumable Transfers

Resuming a transfer must not bypass security checks.

Requirements:
- Verify previously received chunks before reusing them.
- Validate every newly received chunk.
- Track transfer state safely.
- Avoid marking incomplete packages as complete.
- Recheck required data before reconstruction.

## 9. Dependencies and Updates

TrimTitan should use maintained dependencies and review security advisories.

Recommended practices:
- Keep Rust dependencies reasonably up to date.
- Review dependency changes before merging.
- Run automated tests in continuous integration.
- Add dependency and vulnerability checks where practical.
- Avoid committing credentials, private keys, or other secrets.
- Review changes that affect cryptography, networking, or file extraction carefully.

## 10. Reporting a Vulnerability

If you discover a security issue, report it privately to the project maintainer before publishing technical details.

Include:
- A description of the issue.
- The affected version or commit, if known.
- Steps to reproduce the issue.
- The potential impact.
- Any suggested mitigation.

Do not include real credentials, private keys, or other sensitive data in a report.

A dedicated security contact can be added when the project establishes an official reporting channel.

## 11. Current Implementation Status

The following protections are planned and should not be assumed to exist until implemented and tested:
- Encrypted peer-to-peer transport.
- Authenticated peer connections.
- Package manifests and cryptographic hash verification.
- Secure room-code generation and access control.
- Safe reconstruction and extraction validation.
- Package signatures and installation safeguards.

Contributions involving security-sensitive functionality should include appropriate tests and documentation.


