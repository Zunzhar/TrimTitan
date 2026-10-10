use std::path::PathBuf;

#[derive(Debug, thiserror::Error)]
pub enum TrimTitanError {
    #[error("I/O error: {0}")]
    Io(#[from] std::io::Error),

    #[error("input path is not a regular file: {0}")]
    NotAFile(PathBuf),

    #[error("chunk size must be greater than zero")]
    InvalidChunkSize,

    #[error("output directory already exists: {0}")]
    OutputExists(PathBuf),
}
