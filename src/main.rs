use clap::Parser;
use trimtitan::cli::{Cli, Commands};
use trimtitan::chunker;
use trimtitan::error::TrimTitanError;

fn main() {
    if let Err(err) = run() {
        eprintln!("TrimTitan error: {err}");
        std::process::exit(1);
    }
}

fn run() -> Result<(), TrimTitanError> {
    let cli = Cli::parse();

    match cli.command {
        Commands::Inspect { input } => {
            let metadata = std::fs::metadata(&input)?;
            if !metadata.is_file() {
                return Err(TrimTitanError::NotAFile(input));
            }
            println!("File: {}", input.display());
            println!("Size: {} bytes", metadata.len());
            println!("Size: {:.3} GiB", metadata.len() as f64 / 1024_f64.powi(3));
            println!("Status: metadata inspected; no data was modified.");
        }
        Commands::Chunk {
            input,
            output_dir,
            chunk_size_mib,
        } => {
            let paths = chunker::split_file(&input, &output_dir, chunk_size_mib)?;
            println!("Created {} chunk(s) in {}", paths.len(), output_dir.display());
            for path in paths {
                println!("  {}", path.display());
            }
            println!("Note: these are raw chunks, not compressed or encrypted.");
        }
    }

    Ok(())
}
