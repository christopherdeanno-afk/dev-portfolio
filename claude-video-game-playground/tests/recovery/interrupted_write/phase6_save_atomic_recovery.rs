//! Interruption regression coverage for candidate/journal/backup promotion.

use std::{
    fs,
    path::PathBuf,
    sync::atomic::{AtomicU64, Ordering},
};

use procedural_snes_plus_game::{
    generation::master_seed::MasterSeed,
    save::{
        atomic_write::{CommitFailurePoint, SaveRepository, SaveSlot, SaveStorageError},
        manifest::{SaveChunk, SaveManifest, SaveVersionSet},
        recovery::RecoveryOutcome,
    },
};

static NEXT_DIRECTORY: AtomicU64 = AtomicU64::new(0);

fn temp_directory(label: &str) -> PathBuf {
    let number = NEXT_DIRECTORY.fetch_add(1, Ordering::Relaxed);
    std::env::temp_dir().join(format!(
        "procedural-snes-save-{label}-{}-{number}",
        std::process::id()
    ))
}

fn document(value: u8) -> SaveManifest {
    SaveManifest::new(
        "dev-build-1",
        MasterSeed::from_bytes([0x81; 32]),
        SaveVersionSet::current_v1(),
        vec![SaveChunk::new("player.state", vec![value]).unwrap()],
    )
    .unwrap()
}

#[test]
fn every_injected_pre_promotion_interruption_preserves_the_prior_primary() {
    for point in [
        CommitFailurePoint::AfterCandidateSync,
        CommitFailurePoint::AfterJournalSync,
        CommitFailurePoint::AfterBackupSync,
        CommitFailurePoint::BeforePrimaryPromotion,
    ] {
        let directory = temp_directory("interrupt");
        let repository = SaveRepository::new(&directory, SaveSlot::new("slot-1").unwrap());
        let original = document(1);
        repository.commit(&original).unwrap();

        assert!(matches!(
            repository.commit_with_failure_injection(&document(2), Some(point)),
            Err(SaveStorageError::SimulatedInterruption(actual)) if actual == point
        ));
        assert_eq!(
            repository.recover().unwrap(),
            RecoveryOutcome::PrimaryIntact(original)
        );
        fs::remove_dir_all(directory).unwrap();
    }
}

#[test]
fn committed_candidate_recovers_when_the_primary_is_lost_after_journaling() {
    let directory = temp_directory("candidate");
    let repository = SaveRepository::new(&directory, SaveSlot::new("slot-2").unwrap());
    let original = document(1);
    let candidate = document(2);
    repository.commit(&original).unwrap();
    assert!(matches!(
        repository
            .commit_with_failure_injection(&candidate, Some(CommitFailurePoint::AfterJournalSync)),
        Err(SaveStorageError::SimulatedInterruption(
            CommitFailurePoint::AfterJournalSync
        ))
    ));
    fs::remove_file(repository.primary_path()).unwrap();

    assert_eq!(
        repository.recover().unwrap(),
        RecoveryOutcome::CandidatePromoted(candidate.clone())
    );
    assert_eq!(repository.load_primary().unwrap(), candidate);
    fs::remove_dir_all(directory).unwrap();
}
