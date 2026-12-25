//! Candidate-write, backup, promotion, and recovery for one local save slot.

use core::fmt;
use std::{
    fs::{self, File, OpenOptions},
    io::{self, Write},
    path::{Path, PathBuf},
};

use crate::save::{
    backups::{stage_backup_restore, update_backup},
    manifest::SaveManifest,
    recovery::RecoveryOutcome,
    serialization::{SaveCodecError, decode, encode},
};

const JOURNAL_MARKER: &[u8] = b"procedural-snes-plus-game/save-transaction/v1\n";

/// A validated local save-slot name, never a path supplied by a caller.
#[derive(Clone, Debug, Eq, Hash, PartialEq)]
pub struct SaveSlot(String);

impl SaveSlot {
    /// Accepts a short ASCII slot identifier safe to use as one filename stem.
    pub fn new(value: impl Into<String>) -> Result<Self, SaveStorageError> {
        let value = value.into();
        if value.is_empty()
            || value.len() > 64
            || !value
                .bytes()
                .all(|byte| byte.is_ascii_alphanumeric() || byte == b'-' || byte == b'_')
        {
            return Err(SaveStorageError::InvalidSlotName);
        }
        Ok(Self(value))
    }

    #[must_use]
    pub fn as_str(&self) -> &str {
        &self.0
    }
}

/// Deterministic interruption points used only by recovery regression tests.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum CommitFailurePoint {
    AfterCandidateSync,
    AfterJournalSync,
    AfterBackupSync,
    BeforePrimaryPromotion,
}

/// Completion details for a successfully promoted save candidate.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct CommitReceipt {
    pub backup_created: bool,
    /// A cleanup failure is recoverable because the new primary is already valid.
    pub journal_cleanup_pending: bool,
}

/// A filesystem-backed local repository for one validated slot.
#[derive(Clone, Debug)]
pub struct SaveRepository {
    directory: PathBuf,
    slot: SaveSlot,
}

impl SaveRepository {
    /// Binds one slot to a directory controlled by the calling application.
    pub fn new(directory: impl Into<PathBuf>, slot: SaveSlot) -> Self {
        Self {
            directory: directory.into(),
            slot,
        }
    }

    #[must_use]
    pub fn primary_path(&self) -> PathBuf {
        self.path_with_suffix(".save")
    }

    #[must_use]
    pub fn backup_path(&self) -> PathBuf {
        self.path_with_suffix(".save.backup")
    }

    /// Loads only the current primary file; callers needing repair use `recover`.
    pub fn load_primary(&self) -> Result<SaveManifest, SaveStorageError> {
        self.read_document(&self.primary_path())
    }

    /// Recovers a slot from a valid primary, committed candidate, or retained backup.
    ///
    /// Unknown future or migration-required primary versions are returned unchanged:
    /// recovery must never replace them with an older backup.
    pub fn recover(&self) -> Result<RecoveryOutcome, SaveStorageError> {
        let primary = self.primary_path();
        let candidate = self.candidate_path();
        let journal = self.journal_path();
        let backup = self.backup_path();

        if primary.exists() {
            match self.read_document(&primary) {
                Ok(manifest) => {
                    self.cleanup_transaction_artifacts();
                    return Ok(RecoveryOutcome::PrimaryIntact(manifest));
                }
                Err(SaveStorageError::Codec(error)) if error.is_recoverable_corruption() => {}
                Err(error) => return Err(error),
            }
        }

        if journal.exists() && candidate.exists() {
            if let Ok(manifest) = self.read_document(&candidate) {
                fs::rename(&candidate, &primary).map_err(|source| SaveStorageError::Io {
                    action: "promote recovered candidate",
                    source,
                })?;
                self.sync_directory()?;
                let _ = self.remove_if_exists(&journal);
                return Ok(RecoveryOutcome::CandidatePromoted(manifest));
            }
        }

        if backup.exists() {
            if let Ok(manifest) = self.read_document(&backup) {
                let _ = self.remove_if_exists(&candidate);
                stage_backup_restore(&backup, &candidate).map_err(|source| {
                    SaveStorageError::Io {
                        action: "stage backup restore",
                        source,
                    }
                })?;
                fs::rename(&candidate, &primary).map_err(|source| SaveStorageError::Io {
                    action: "promote restored backup",
                    source,
                })?;
                self.sync_directory()?;
                let _ = self.remove_if_exists(&journal);
                return Ok(RecoveryOutcome::BackupRestored(manifest));
            }
        }

        if !primary.exists() && !candidate.exists() && !journal.exists() && !backup.exists() {
            return Ok(RecoveryOutcome::NoSave);
        }
        Err(SaveStorageError::NoRecoverableSave)
    }

    /// Commits an encoded, integrity-verified candidate while retaining a backup.
    pub fn commit(&self, manifest: &SaveManifest) -> Result<CommitReceipt, SaveStorageError> {
        self.commit_with_failure_injection(manifest, None)
    }

    /// Test-only deterministic fault injection for interruption/recovery coverage.
    pub fn commit_with_failure_injection(
        &self,
        manifest: &SaveManifest,
        failure_point: Option<CommitFailurePoint>,
    ) -> Result<CommitReceipt, SaveStorageError> {
        match self.recover()? {
            RecoveryOutcome::NoSave | RecoveryOutcome::PrimaryIntact(_) => {}
            RecoveryOutcome::CandidatePromoted(_) | RecoveryOutcome::BackupRestored(_) => {}
        }
        fs::create_dir_all(&self.directory).map_err(|source| SaveStorageError::Io {
            action: "create save directory",
            source,
        })?;

        let encoded = encode(manifest).map_err(SaveStorageError::Codec)?;
        let candidate = self.candidate_path();
        self.write_new_synced(&candidate, &encoded, "write save candidate")?;
        if failure_point == Some(CommitFailurePoint::AfterCandidateSync) {
            return Err(SaveStorageError::SimulatedInterruption(
                CommitFailurePoint::AfterCandidateSync,
            ));
        }

        let journal = self.journal_path();
        self.write_new_synced(&journal, JOURNAL_MARKER, "write save transaction journal")?;
        if failure_point == Some(CommitFailurePoint::AfterJournalSync) {
            return Err(SaveStorageError::SimulatedInterruption(
                CommitFailurePoint::AfterJournalSync,
            ));
        }

        let backup_created = update_backup(
            &self.primary_path(),
            &self.backup_staging_path(),
            &self.backup_path(),
        )
        .map_err(|source| SaveStorageError::Io {
            action: "create save backup",
            source,
        })?;
        self.sync_directory()?;
        if failure_point == Some(CommitFailurePoint::AfterBackupSync) {
            return Err(SaveStorageError::SimulatedInterruption(
                CommitFailurePoint::AfterBackupSync,
            ));
        }
        if failure_point == Some(CommitFailurePoint::BeforePrimaryPromotion) {
            return Err(SaveStorageError::SimulatedInterruption(
                CommitFailurePoint::BeforePrimaryPromotion,
            ));
        }

        fs::rename(&candidate, self.primary_path()).map_err(|source| SaveStorageError::Io {
            action: "promote verified save candidate",
            source,
        })?;
        self.sync_directory()?;
        let journal_cleanup_pending = self.remove_if_exists(&journal).is_err();
        Ok(CommitReceipt {
            backup_created,
            journal_cleanup_pending,
        })
    }

    fn path_with_suffix(&self, suffix: &str) -> PathBuf {
        self.directory
            .join(format!("{}{}", self.slot.as_str(), suffix))
    }

    fn candidate_path(&self) -> PathBuf {
        self.path_with_suffix(".save.candidate")
    }

    fn journal_path(&self) -> PathBuf {
        self.path_with_suffix(".save.journal")
    }

    fn backup_staging_path(&self) -> PathBuf {
        self.path_with_suffix(".save.backup.candidate")
    }

    fn read_document(&self, path: &Path) -> Result<SaveManifest, SaveStorageError> {
        let bytes = fs::read(path).map_err(|source| SaveStorageError::Io {
            action: "read save document",
            source,
        })?;
        decode(&bytes).map_err(SaveStorageError::Codec)
    }

    fn write_new_synced(
        &self,
        path: &Path,
        bytes: &[u8],
        action: &'static str,
    ) -> Result<(), SaveStorageError> {
        let mut file = OpenOptions::new()
            .write(true)
            .create_new(true)
            .open(path)
            .map_err(|source| SaveStorageError::Io { action, source })?;
        file.write_all(bytes)
            .and_then(|()| file.sync_all())
            .map_err(|source| SaveStorageError::Io { action, source })?;
        self.sync_directory()
    }

    fn sync_directory(&self) -> Result<(), SaveStorageError> {
        File::open(&self.directory)
            .and_then(|directory| directory.sync_all())
            .map_err(|source| SaveStorageError::Io {
                action: "sync save directory",
                source,
            })
    }

    fn cleanup_transaction_artifacts(&self) {
        // A valid primary remains authoritative even if cleanup cannot complete;
        // later recovery will retry rather than risking the known-good document.
        let _ = self.remove_if_exists(&self.candidate_path());
        let _ = self.remove_if_exists(&self.journal_path());
        let _ = self.remove_if_exists(&self.backup_staging_path());
    }

    fn remove_if_exists(&self, path: &Path) -> Result<(), io::Error> {
        match fs::remove_file(path) {
            Ok(()) => Ok(()),
            Err(error) if error.kind() == io::ErrorKind::NotFound => Ok(()),
            Err(error) => Err(error),
        }
    }
}

/// Storage failures leave the prior primary or retained backup untouched whenever
/// promotion did not complete; callers can inspect the explicit error/outcome.
#[derive(Debug)]
pub enum SaveStorageError {
    InvalidSlotName,
    Codec(SaveCodecError),
    Io {
        action: &'static str,
        source: io::Error,
    },
    SimulatedInterruption(CommitFailurePoint),
    NoRecoverableSave,
}

impl fmt::Display for SaveStorageError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidSlotName => formatter.write_str("save slot name is invalid"),
            Self::Codec(error) => write!(formatter, "save document error: {error}"),
            Self::Io { action, source } => write!(formatter, "could not {action}: {source}"),
            Self::SimulatedInterruption(point) => {
                write!(formatter, "simulated save interruption at {point:?}")
            }
            Self::NoRecoverableSave => formatter.write_str("no recoverable save document exists"),
        }
    }
}

impl std::error::Error for SaveStorageError {}
