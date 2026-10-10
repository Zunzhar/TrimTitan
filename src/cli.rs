use clap::{Parser, Subcommand};
use std::path::PathBuf;

#[derive(Debug, Parser)]
#[command(name = "trimtitan", version, about = "TrimTitan large-file packaging prototype")]
pub struct Cli {
    #[command(subcommand)]
    pub command: Commands,
}

#[derive(Debug, Subcommand)]
pub enum Commands {
    /// Display basic metadata about a file.
    Inspect {
        /// Path to the input file.
        input: PathBuf,
    },
    /// Split a file into raw chunks (compression and encryption are not implemented yet).
    Chunk {
        /// Path to the input file.
        input: PathBuf,
        /// Directory to create for output chunks.
        output_dir: PathBuf,
        /// Chunk size in MiB (must be greater than zero).
        #[arg(default_value_t = 64)]
        chunk_size_mib: u64,
    },
}
