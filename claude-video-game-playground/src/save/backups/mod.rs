//! Durable backup snapshot helpers used by save promotion.

use std::{
    fs::{self, File},
    io,
    path::Path,
};

/// Copies a verified primary save to a synced staging file and promotes it as backup.
///
/// Any failure occurs before the caller promotes a new primary candidate, leaving
/// the primary save untouched.
pub fn update_backup(
    primary: &Path,
    backup_staging: &Path,
    backup: &Path,
) -> Result<bool, io::Error> {
    if !primary.exists() {
        return Ok(false);
    }
    fs::copy(primary, backup_staging)?;
    File::open(backup_staging)?.sync_all()?;
    fs::rename(backup_staging, backup)?;
    Ok(true)
}

/// Copies a known-good backup to a fresh candidate path for recovery promotion.
pub fn stage_backup_restore(backup: &Path, candidate: &Path) -> Result<(), io::Error> {
    fs::copy(backup, candidate)?;
    File::open(candidate)?.sync_all()
}
