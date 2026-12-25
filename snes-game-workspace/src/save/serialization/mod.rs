//! Explicit canonical binary encoding for the bounded v1 save DTO.

use core::fmt;

use crate::{
    generation::master_seed::MasterSeed,
    save::{
        compatibility::{CompatibilityRoute, route_format_version},
        integrity::{SaveIntegrityError, hash_chunk, hash_envelope},
        manifest::{
            MAX_CHUNK_BYTES, MAX_CHUNKS, MAX_METADATA_BYTES, MAX_TOTAL_CHUNK_BYTES, SAVE_FORMAT_V1,
            SaveChunk, SaveManifest, SaveManifestError, SaveVersionSet,
        },
    },
};

const MAGIC: &[u8; 8] = b"RD5SAVE\0";
const HASH_BYTES: usize = 32;
const MAX_ENCODED_BYTES: usize =
    MAX_TOTAL_CHUNK_BYTES + (MAX_CHUNKS * (MAX_METADATA_BYTES + 48)) + 1024;

/// Encodes a manifest as canonical v1 bytes with chunk and envelope hashes.
pub fn encode(manifest: &SaveManifest) -> Result<Vec<u8>, SaveCodecError> {
    manifest.validate().map_err(SaveCodecError::Manifest)?;

    let mut body = Vec::new();
    body.extend_from_slice(MAGIC);
    write_u16(&mut body, SAVE_FORMAT_V1);
    write_string(&mut body, manifest.game_build())?;
    body.extend_from_slice(manifest.master_seed().as_bytes());
    let versions = manifest.versions();
    write_string(&mut body, &versions.stable_hash_version)?;
    write_string(&mut body, &versions.rng_version)?;
    write_string(&mut body, &versions.generator_version)?;
    write_string(&mut body, &versions.content_version)?;
    write_u32(&mut body, versions.schema_version);
    write_u32(
        &mut body,
        u32::try_from(manifest.chunks().len()).expect("manifest chunk count is bounded"),
    );

    for chunk in manifest.chunks() {
        write_string(&mut body, chunk.id())?;
        write_u64(
            &mut body,
            u64::try_from(chunk.bytes().len()).expect("chunk length is bounded"),
        );
        body.extend_from_slice(chunk.bytes());
        body.extend_from_slice(
            &hash_chunk(chunk.id(), chunk.bytes()).map_err(SaveCodecError::Integrity)?,
        );
    }

    if body.len() > MAX_ENCODED_BYTES {
        return Err(SaveCodecError::EncodedDocumentTooLarge { length: body.len() });
    }
    let envelope = hash_envelope(&body).map_err(SaveCodecError::Integrity)?;
    body.extend_from_slice(&envelope);
    Ok(body)
}

/// Decodes and fully validates canonical v1 save bytes before constructing DTOs.
pub fn decode(bytes: &[u8]) -> Result<SaveManifest, SaveCodecError> {
    if bytes.len() > MAX_ENCODED_BYTES + HASH_BYTES {
        return Err(SaveCodecError::EncodedDocumentTooLarge {
            length: bytes.len(),
        });
    }
    if bytes.len() < MAGIC.len() + 2 + HASH_BYTES {
        return Err(SaveCodecError::UnexpectedEnd);
    }

    let (body, actual_envelope) = bytes.split_at(bytes.len() - HASH_BYTES);
    let expected_envelope = hash_envelope(body).map_err(SaveCodecError::Integrity)?;
    if actual_envelope != expected_envelope {
        return Err(SaveCodecError::EnvelopeIntegrityMismatch);
    }

    let mut reader = Reader::new(body);
    if reader.read_exact(MAGIC.len())? != MAGIC {
        return Err(SaveCodecError::InvalidMagic);
    }
    let format_version = reader.read_u16()?;
    match route_format_version(format_version) {
        CompatibilityRoute::DirectV1 => {}
        CompatibilityRoute::MigrationRequired { found } => {
            return Err(SaveCodecError::MigrationRequired { found });
        }
        CompatibilityRoute::FutureVersion { found } => {
            return Err(SaveCodecError::FutureVersion { found });
        }
    }

    let game_build = reader.read_string("game_build")?;
    let master_seed = MasterSeed::from_bytes(reader.read_array()?);
    let versions = SaveVersionSet::new(
        reader.read_string("stable_hash_version")?,
        reader.read_string("rng_version")?,
        reader.read_string("generator_version")?,
        reader.read_string("content_version")?,
        reader.read_u32()?,
    )
    .map_err(SaveCodecError::Manifest)?;
    let chunk_count = usize::try_from(reader.read_u32()?).expect("u32 fits usize");
    if chunk_count > MAX_CHUNKS {
        return Err(SaveCodecError::TooManyChunks { count: chunk_count });
    }

    let mut chunks = Vec::with_capacity(chunk_count);
    let mut previous_id: Option<String> = None;
    let mut total_bytes = 0_usize;
    for _ in 0..chunk_count {
        let id = reader.read_string("chunk_id")?;
        if previous_id
            .as_deref()
            .is_some_and(|previous| previous >= id.as_str())
        {
            return Err(SaveCodecError::NonCanonicalChunkOrder);
        }
        let length = reader.read_u64()?;
        let length = usize::try_from(length).map_err(|_| SaveCodecError::ChunkTooLarge {
            id: id.clone(),
            length: u64::MAX,
        })?;
        if length > MAX_CHUNK_BYTES {
            return Err(SaveCodecError::ChunkTooLarge {
                id,
                length: length as u64,
            });
        }
        total_bytes = total_bytes
            .checked_add(length)
            .ok_or(SaveCodecError::TotalChunksTooLarge)?;
        if total_bytes > MAX_TOTAL_CHUNK_BYTES {
            return Err(SaveCodecError::TotalChunksTooLarge);
        }
        let payload = reader.read_exact(length)?.to_vec();
        let actual_chunk_hash: [u8; HASH_BYTES] = reader.read_array()?;
        let expected_chunk_hash = hash_chunk(&id, &payload).map_err(SaveCodecError::Integrity)?;
        if actual_chunk_hash != expected_chunk_hash {
            return Err(SaveCodecError::ChunkIntegrityMismatch { id });
        }
        previous_id = Some(id.clone());
        chunks.push(SaveChunk::new(id, payload).map_err(SaveCodecError::Manifest)?);
    }
    if !reader.is_finished() {
        return Err(SaveCodecError::TrailingBytes);
    }

    SaveManifest::from_decoded(format_version, game_build, master_seed, versions, chunks)
        .map_err(SaveCodecError::Manifest)
}

/// Errors from untrusted local-save byte parsing or canonical encoding.
#[derive(Clone, Debug, Eq, PartialEq)]
pub enum SaveCodecError {
    Manifest(SaveManifestError),
    Integrity(SaveIntegrityError),
    UnexpectedEnd,
    InvalidMagic,
    InvalidUtf8 { field: &'static str },
    MetadataTooLong { field: &'static str, length: usize },
    MigrationRequired { found: u16 },
    FutureVersion { found: u16 },
    TooManyChunks { count: usize },
    ChunkTooLarge { id: String, length: u64 },
    TotalChunksTooLarge,
    NonCanonicalChunkOrder,
    ChunkIntegrityMismatch { id: String },
    EnvelopeIntegrityMismatch,
    TrailingBytes,
    EncodedDocumentTooLarge { length: usize },
}

impl SaveCodecError {
    /// Whether this error can safely trigger backup/candidate recovery.
    #[must_use]
    pub const fn is_recoverable_corruption(&self) -> bool {
        matches!(
            self,
            Self::UnexpectedEnd
                | Self::InvalidMagic
                | Self::InvalidUtf8 { .. }
                | Self::MetadataTooLong { .. }
                | Self::TooManyChunks { .. }
                | Self::ChunkTooLarge { .. }
                | Self::TotalChunksTooLarge
                | Self::NonCanonicalChunkOrder
                | Self::ChunkIntegrityMismatch { .. }
                | Self::EnvelopeIntegrityMismatch
                | Self::TrailingBytes
                | Self::EncodedDocumentTooLarge { .. }
        )
    }
}

impl fmt::Display for SaveCodecError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Manifest(error) => write!(formatter, "invalid save manifest: {error}"),
            Self::Integrity(error) => write!(formatter, "save integrity failure: {error}"),
            Self::UnexpectedEnd => formatter.write_str("truncated save document"),
            Self::InvalidMagic => formatter.write_str("invalid save magic"),
            Self::InvalidUtf8 { field } => write!(formatter, "invalid UTF-8 in save {field}"),
            Self::MetadataTooLong { field, length } => {
                write!(formatter, "save {field} length {length} exceeds v1 bound")
            }
            Self::MigrationRequired { found } => {
                write!(formatter, "save format {found} needs an explicit migration")
            }
            Self::FutureVersion { found } => write!(
                formatter,
                "save format {found} is newer than this reader and was left untouched"
            ),
            Self::TooManyChunks { count } => {
                write!(formatter, "save contains too many chunks: {count}")
            }
            Self::ChunkTooLarge { id, length } => {
                write!(formatter, "save chunk {id:?} is too large: {length}")
            }
            Self::TotalChunksTooLarge => formatter.write_str("save chunks exceed total v1 bound"),
            Self::NonCanonicalChunkOrder => formatter.write_str("save chunks are not canonical"),
            Self::ChunkIntegrityMismatch { id } => {
                write!(formatter, "integrity mismatch for save chunk {id:?}")
            }
            Self::EnvelopeIntegrityMismatch => {
                formatter.write_str("save envelope integrity mismatch")
            }
            Self::TrailingBytes => formatter.write_str("save contains trailing bytes"),
            Self::EncodedDocumentTooLarge { length } => {
                write!(formatter, "encoded save length {length} exceeds v1 bound")
            }
        }
    }
}

impl std::error::Error for SaveCodecError {}

fn write_u16(bytes: &mut Vec<u8>, value: u16) {
    bytes.extend_from_slice(&value.to_le_bytes());
}

fn write_u32(bytes: &mut Vec<u8>, value: u32) {
    bytes.extend_from_slice(&value.to_le_bytes());
}

fn write_u64(bytes: &mut Vec<u8>, value: u64) {
    bytes.extend_from_slice(&value.to_le_bytes());
}

fn write_string(bytes: &mut Vec<u8>, value: &str) -> Result<(), SaveCodecError> {
    if value.len() > MAX_METADATA_BYTES {
        return Err(SaveCodecError::MetadataTooLong {
            field: "metadata",
            length: value.len(),
        });
    }
    bytes.extend_from_slice(&(value.len() as u32).to_le_bytes());
    bytes.extend_from_slice(value.as_bytes());
    Ok(())
}

struct Reader<'a> {
    bytes: &'a [u8],
    position: usize,
}

impl<'a> Reader<'a> {
    const fn new(bytes: &'a [u8]) -> Self {
        Self { bytes, position: 0 }
    }

    fn read_exact(&mut self, length: usize) -> Result<&'a [u8], SaveCodecError> {
        let end = self
            .position
            .checked_add(length)
            .ok_or(SaveCodecError::UnexpectedEnd)?;
        let value = self
            .bytes
            .get(self.position..end)
            .ok_or(SaveCodecError::UnexpectedEnd)?;
        self.position = end;
        Ok(value)
    }

    fn read_array<const N: usize>(&mut self) -> Result<[u8; N], SaveCodecError> {
        self.read_exact(N)?
            .try_into()
            .map_err(|_| SaveCodecError::UnexpectedEnd)
    }

    fn read_u16(&mut self) -> Result<u16, SaveCodecError> {
        Ok(u16::from_le_bytes(self.read_array()?))
    }

    fn read_u32(&mut self) -> Result<u32, SaveCodecError> {
        Ok(u32::from_le_bytes(self.read_array()?))
    }

    fn read_u64(&mut self) -> Result<u64, SaveCodecError> {
        Ok(u64::from_le_bytes(self.read_array()?))
    }

    fn read_string(&mut self, field: &'static str) -> Result<String, SaveCodecError> {
        let length = usize::try_from(self.read_u32()?).expect("u32 fits usize");
        if length > MAX_METADATA_BYTES {
            return Err(SaveCodecError::MetadataTooLong { field, length });
        }
        let bytes = self.read_exact(length)?;
        let value = core::str::from_utf8(bytes)
            .map_err(|_| SaveCodecError::InvalidUtf8 { field })?
            .to_owned();
        Ok(value)
    }

    const fn is_finished(&self) -> bool {
        self.position == self.bytes.len()
    }
}
