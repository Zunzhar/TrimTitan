use crate::error::TrimTitanError;
use std::fs::{self, File, OpenOptions};
use std::io::{BufReader, Read, Write};
use std::path::{Path, PathBuf};

/// Split a file into sequential raw chunks using bounded memory.
///
/// `chunk_size_mib` is measured in MiB (1 MiB = 1,048,576 bytes).
/// Refuses to write into an output directory that already exists to avoid
/// accidentally overwriting previous output.
pub fn split_file(
    input: &Path,
    output_dir: &Path,
    chunk_size_mib: u64,
) -> Result<Vec<PathBuf>, TrimTitanError> {
    if chunk_size_mib == 0 {
        return Err(TrimTitanError::InvalidChunkSize);
    }

    let metadata = fs::metadata(input)?;
    if !metadata.is_file() {
        return Err(TrimTitanError::NotAFile(input.to_path_buf()));
    }

    if output_dir.exists() {
        return Err(TrimTitanError::OutputExists(output_dir.to_path_buf()));
    }

    fs::create_dir_all(output_dir)?;
    let chunk_size = usize::try_from(chunk_size_mib)
        .ok()
        .and_then(|v| v.checked_mul(1024 * 1024))
        .ok_or(TrimTitanError::InvalidChunkSize)?;

    let file = File::open(input)?;
    let mut reader = BufReader::new(file);
    let mut buffer = vec![0_u8; chunk_size];
    let mut paths = Vec::new();
    let mut index: u64 = 0;

    loop {
        let mut filled = 0;
        while filled < buffer.len() {
            let read = reader.read(&mut buffer[filled..])?;
            if read == 0 {
                break;
            }
            filled += read;
        }

        if filled == 0 {
            break;
        }

        let path = output_dir.join(format!("chunk-{index:06}.bin"));
        let mut options = OpenOptions::new();
        options.write(true).create_new(true);
        let mut out = options.open(&path)?;
        out.write_all(&buffer[..filled])?;
        out.sync_all()?;
        paths.push(path);
        index += 1;

        if filled < buffer.len() {
            break;
        }
    }

    Ok(paths)
}

#[cfg(test)]
mod tests {
    use super::split_file;
    use std::fs;

    #[test]
    fn splits_file_into_expected_chunks() {
        let temp = tempfile::tempdir().unwrap();
        let input = temp.path().join("input.bin");
        let output = temp.path().join("chunks");
        fs::write(&input, b"abcdefghij").unwrap();

        // Use a tiny file and 1 MiB chunk: expect exactly one chunk.
        let paths = split_file(&input, &output, 1).unwrap();
        assert_eq!(paths.len(), 1);
        assert_eq!(fs::read(&paths[0]).unwrap(), b"abcdefghij");
    }

    #[test]
    fn refuses_existing_output_directory() {
        let temp = tempfile::tempdir().unwrap();
        let input = temp.path().join("input.bin");
        let output = temp.path().join("chunks");
        fs::write(&input, b"hello").unwrap();
        fs::create_dir(&output).unwrap();

        assert!(split_file(&input, &output, 1).is_err());
    }

    #[test]
    fn rejects_zero_chunk_size() {
        let temp = tempfile::tempdir().unwrap();
        let input = temp.path().join("input.bin");
        let output = temp.path().join("chunks");
        fs::write(&input, b"hello").unwrap();

        assert!(split_file(&input, &output, 0).is_err());
    }
}
