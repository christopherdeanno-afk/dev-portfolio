//! Explicit v1 save-manifest data transfer objects and bounds.

use core::fmt;

use crate::generation::master_seed::MasterSeed;

/// The only logical save format this pass can write or load directly.
pub const SAVE_FORMAT_V1: u16 = 1;
/// Maximum printable-ASCII bytes in a version or build metadata field.
pub const MAX_METADATA_BYTES: usize = 128;
/// Maximum opaque chunks retained by one v1 save foundation document.
pub const MAX_CHUNKS: usize = 1_024;
/// Maximum bytes in one opaque chunk.
pub const MAX_CHUNK_BYTES: usize = 16 * 1024 * 1024;
/// Maximum combined opaque chunk bytes.
pub const MAX_TOTAL_CHUNK_BYTES: usize = 64 * 1024 * 1024;

/// Version lineage required to interpret a persisted document safely.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct SaveVersionSet {
    pub stable_hash_version: String,
    pub rng_version: String,
    pub generator_version: String,
    pub content_version: String,
    pub schema_version: u32,
}

impl SaveVersionSet {
    /// Builds a version lineage for a new v1 save document.
    pub fn new(
        stable_hash_version: impl Into<String>,
        rng_version: impl Into<String>,
        generator_version: impl Into<String>,
        content_version: impl Into<String>,
        schema_version: u32,
    ) -> Result<Self, SaveManifestError> {
        let versions = Self {
            stable_hash_version: stable_hash_version.into(),
            rng_version: rng_version.into(),
            generator_version: generator_version.into(),
            content_version: content_version.into(),
            schema_version,
        };
        versions.validate()?;
        Ok(versions)
    }

    /// Returns the version names emitted by this repository's v1 foundation.
    #[must_use]
    pub fn current_v1() -> Self {
        Self {
            stable_hash_version: "stable-hash-v1".to_owned(),
            rng_version: "xoshiro256++-v1".to_owned(),
            generator_version: "generator-v1".to_owned(),
            content_version: "content-v1".to_owned(),
            schema_version: 1,
        }
    }

    /// Returns the version lineage emitted by the current session-save v2
    /// document while retaining the v1 manifest envelope.
    #[must_use]
    pub fn current_v2() -> Self {
        Self {
            stable_hash_version: "stable-hash-v1".to_owned(),
            rng_version: "xoshiro256++-v1".to_owned(),
            generator_version: "generator-v1".to_owned(),
            content_version: "content-v1".to_owned(),
            schema_version: 2,
        }
    }

    pub(crate) fn validate(&self) -> Result<(), SaveManifestError> {
        validate_metadata("stable_hash_version", &self.stable_hash_version)?;
        validate_metadata("rng_version", &self.rng_version)?;
        validate_metadata("generator_version", &self.generator_version)?;
        validate_metadata("content_version", &self.content_version)?;
        if self.schema_version == 0 {
            return Err(SaveManifestError::InvalidSchemaVersion);
        }
        Ok(())
    }
}

/// One opaque, owner-defined serialized state payload in a save manifest.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct SaveChunk {
    id: String,
    bytes: Vec<u8>,
}

impl SaveChunk {
    /// Creates one bounded chunk with a persistent printable-ASCII identifier.
    pub fn new(id: impl Into<String>, bytes: Vec<u8>) -> Result<Self, SaveManifestError> {
        let chunk = Self {
            id: id.into(),
            bytes,
        };
        chunk.validate()?;
        Ok(chunk)
    }

    #[must_use]
    pub fn id(&self) -> &str {
        &self.id
    }

    #[must_use]
    pub fn bytes(&self) -> &[u8] {
        &self.bytes
    }

    pub(crate) fn validate(&self) -> Result<(), SaveManifestError> {
        validate_metadata("chunk_id", &self.id)?;
        if self.bytes.len() > MAX_CHUNK_BYTES {
            return Err(SaveManifestError::ChunkTooLarge {
                id: self.id.clone(),
                length: self.bytes.len(),
            });
        }
        Ok(())
    }
}

/// Canonical, logical v1 save document.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct SaveManifest {
    format_version: u16,
    game_build: String,
    master_seed: MasterSeed,
    versions: SaveVersionSet,
    chunks: Vec<SaveChunk>,
}

impl SaveManifest {
    /// Creates a v1 manifest and canonicalizes its chunk ordering by stable ID.
    pub fn new(
        game_build: impl Into<String>,
        master_seed: MasterSeed,
        versions: SaveVersionSet,
        mut chunks: Vec<SaveChunk>,
    ) -> Result<Self, SaveManifestError> {
        chunks.sort_by(|left, right| left.id.cmp(&right.id));
        let manifest = Self {
            format_version: SAVE_FORMAT_V1,
            game_build: game_build.into(),
            master_seed,
            versions,
            chunks,
        };
        manifest.validate()?;
        Ok(manifest)
    }

    /// Returns the save format version encoded by this manifest.
    #[must_use]
    pub const fn format_version(&self) -> u16 {
        self.format_version
    }

    #[must_use]
    pub fn game_build(&self) -> &str {
        &self.game_build
    }

    #[must_use]
    pub const fn master_seed(&self) -> MasterSeed {
        self.master_seed
    }

    #[must_use]
    pub fn versions(&self) -> &SaveVersionSet {
        &self.versions
    }

    #[must_use]
    pub fn chunks(&self) -> &[SaveChunk] {
        &self.chunks
    }

    pub(crate) fn from_decoded(
        format_version: u16,
        game_build: String,
        master_seed: MasterSeed,
        versions: SaveVersionSet,
        chunks: Vec<SaveChunk>,
    ) -> Result<Self, SaveManifestError> {
        let manifest = Self {
            format_version,
            game_build,
            master_seed,
            versions,
            chunks,
        };
        manifest.validate()?;
        Ok(manifest)
    }

    pub(crate) fn validate(&self) -> Result<(), SaveManifestError> {
        if self.format_version != SAVE_FORMAT_V1 {
            return Err(SaveManifestError::UnsupportedFormatVersion {
                found: self.format_version,
            });
        }
        validate_metadata("game_build", &self.game_build)?;
        self.versions.validate()?;
        if self.chunks.len() > MAX_CHUNKS {
            return Err(SaveManifestError::TooManyChunks {
                count: self.chunks.len(),
            });
        }

        let mut total_bytes = 0_usize;
        let mut previous: Option<&str> = None;
        for chunk in &self.chunks {
            chunk.validate()?;
            if let Some(previous) = previous {
                if previous >= chunk.id() {
                    return Err(SaveManifestError::NonCanonicalChunkOrder);
                }
            }
            total_bytes = total_bytes
                .checked_add(chunk.bytes.len())
                .ok_or(SaveManifestError::TotalChunksTooLarge { length: usize::MAX })?;
            previous = Some(chunk.id());
        }
        if total_bytes > MAX_TOTAL_CHUNK_BYTES {
            return Err(SaveManifestError::TotalChunksTooLarge {
                length: total_bytes,
            });
        }
        Ok(())
    }
}

/// Manifest validation errors that are safe to expose to local diagnostics.
#[derive(Clone, Debug, Eq, PartialEq)]
pub enum SaveManifestError {
    EmptyMetadata { field: &'static str },
    NonCanonicalMetadata { field: &'static str },
    MetadataTooLong { field: &'static str, length: usize },
    InvalidSchemaVersion,
    ChunkTooLarge { id: String, length: usize },
    TooManyChunks { count: usize },
    TotalChunksTooLarge { length: usize },
    NonCanonicalChunkOrder,
    UnsupportedFormatVersion { found: u16 },
}

impl fmt::Display for SaveManifestError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::EmptyMetadata { field } => write!(formatter, "save {field} cannot be empty"),
            Self::NonCanonicalMetadata { field } => {
                write!(formatter, "save {field} must be printable ASCII")
            }
            Self::MetadataTooLong { field, length } => write!(
                formatter,
                "save {field} length {length} exceeds the v1 metadata bound"
            ),
            Self::InvalidSchemaVersion => formatter.write_str("save schema version cannot be zero"),
            Self::ChunkTooLarge { id, length } => {
                write!(
                    formatter,
                    "save chunk {id:?} length {length} exceeds the v1 bound"
                )
            }
            Self::TooManyChunks { count } => write!(formatter, "save has too many chunks: {count}"),
            Self::TotalChunksTooLarge { length } => write!(
                formatter,
                "combined save chunks length {length} exceeds the v1 bound"
            ),
            Self::NonCanonicalChunkOrder => {
                formatter.write_str("save chunks must be strictly ordered by unique ID")
            }
            Self::UnsupportedFormatVersion { found } => {
                write!(formatter, "save format version {found} is not v1")
            }
        }
    }
}

impl std::error::Error for SaveManifestError {}

pub(crate) fn validate_metadata(field: &'static str, value: &str) -> Result<(), SaveManifestError> {
    if value.is_empty() {
        return Err(SaveManifestError::EmptyMetadata { field });
    }
    if value.len() > MAX_METADATA_BYTES {
        return Err(SaveManifestError::MetadataTooLong {
            field,
            length: value.len(),
        });
    }
    if !value.bytes().all(|byte| (0x20..=0x7e).contains(&byte)) {
        return Err(SaveManifestError::NonCanonicalMetadata { field });
    }
    Ok(())
}
