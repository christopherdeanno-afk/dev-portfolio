//! Corruption and backup-restoration regression coverage for v1 saves.

use std::{
    fs,
    path::PathBuf,
    sync::atomic::{AtomicU64, Ordering},
};

use procedural_snes_plus_game::{
    generation::master_seed::MasterSeed,
    save::{
        atomic_write::{SaveRepository, SaveSlot},
        manifest::{SaveChunk, SaveManifest, SaveVersionSet},
        recovery::RecoveryOutcome,
    },
};

static NEXT_DIRECTORY: AtomicU64 = AtomicU64::new(0);

fn temp_directory() -> PathBuf {
    let number = NEXT_DIRECTORY.fetch_add(1, Ordering::Relaxed);
    std::env::temp_dir().join(format!(
        "procedural-snes-save-corruption-{}-{number}",
        std::process::id()
    ))
}

fn document(value: u8) -> SaveManifest {
    SaveManifest::new(
        "dev-build-1",
        MasterSeed::from_bytes([0x82; 32]),
        SaveVersionSet::current_v1(),
        vec![SaveChunk::new("world.state", vec![value]).unwrap()],
    )
    .unwrap()
}

#[test]
fn corrupt_primary_restores_the_retained_known_good_backup() {
    let directory = temp_directory();
    let repository = SaveRepository::new(&directory, SaveSlot::new("slot-3").unwrap());
    let backup = document(3);
    let newest = document(4);
    repository.commit(&backup).unwrap();
    let receipt = repository.commit(&newest).unwrap();
    assert!(receipt.backup_created);

    fs::write(repository.primary_path(), b"corrupted-save").unwrap();
    assert_eq!(
        repository.recover().unwrap(),
        RecoveryOutcome::BackupRestored(backup.clone())
    );
    assert_eq!(repository.load_primary().unwrap(), backup);
    fs::remove_dir_all(directory).unwrap();
}
