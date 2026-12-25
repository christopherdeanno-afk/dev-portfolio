//! Deterministic composition of a Valdoth region, town, and Great Wound slice.
//!
//! This first vertical slice deliberately composes semantic content only.  It
//! does not yet instantiate terrain, actors, assets, or a persistent quest
//! state; those consumers receive stable selected content IDs from this owner.

use std::{
    collections::{BTreeMap, BTreeSet, VecDeque},
    error::Error,
    fmt,
    fs::File,
    io::{BufRead, BufReader},
    path::{Path, PathBuf},
};

use serde::Deserialize;

use crate::generation::{
    deterministic_rng::DeterministicRngError,
    dungeons::{DungeonPreviewError, GeneratedDungeonFloor, ValdothDungeonPreviewGenerator},
    master_seed::MasterSeed,
    rng_streams::{NamedStream, NamedStreamError, StreamDomain, derive_rng},
    stream_derivation::StreamIdentityPart::{Number, Text},
};

/// Stable package identity for the imported Valdoth Pass 08 content set.
pub const VALDOTH_PACKAGE_ID: &str = "valdoth.content.0_9_0";
/// Frozen generator version for this semantic world-slice composer.
pub const VALDOTH_WORLD_SLICE_GENERATOR_VERSION: &str = "valdoth-world-slice-v1";
/// Frozen generator version for the bounded linked-world/dungeon preview.
pub const VALDOTH_EXPEDITION_PREVIEW_VERSION: &str = "valdoth-expedition-preview-v2";
/// The complete record count declared by the imported content package.
pub const VALDOTH_TOTAL_RECORDS: u64 = 137_446;
/// The Pass 08 semantic record count consumed by this first generator.
pub const VALDOTH_PASS08_RECORDS: usize = 10_000;

const PASS08_WORLD_SHARD: &str =
    "valdoth_payload/compiled_library/world/pass_08_world_depth_valdoth_content_0_9_0.jsonl";
const PASS08_PRESENTATION_SHARD: &str = "valdoth_payload/compiled_library/presentation/pass_08_presentation_semantics_valdoth_content_0_9_0.jsonl";
const PASS08_QUEST_SHARD: &str =
    "valdoth_payload/compiled_library/quest/pass_08_consequence_chains_valdoth_content_0_9_0.jsonl";

/// A compact, player-safe excerpt selected from the structured content set.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct ContentExcerpt {
    /// Stable content identity persisted by future generated-world state.
    pub id: String,
    /// The record's semantic kind, not a filename or raw asset identity.
    pub kind: String,
    /// World/narrative prose or a presentation selection rule.
    pub prose: String,
    /// Explicit semantic audio-family references when the record has them.
    pub audio_family_refs: Vec<String>,
    /// Presentation capabilities required by a future resolver.
    pub required_capabilities: Vec<String>,
}

/// One deterministic, cross-domain slice for a region and its associated town
/// and Great Wound.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedWorldSlice {
    pub content_version: String,
    pub generator_version: String,
    pub region_slot: u8,
    pub town_slot: u8,
    pub wound_slot: u8,
    pub historical_cause: ContentExcerpt,
    pub rising_response: ContentExcerpt,
    pub visual_requirement: ContentExcerpt,
    pub audio_requirement: ContentExcerpt,
    pub audio_family: ContentExcerpt,
    pub quest_consequence: ContentExcerpt,
}

/// A bounded route through one generated overworld preview from town to descent.
/// The semantic `Floor`/`Wall` roles are diagnostic geometry, not a final
/// overworld terrain, biome, tileset, or persistent world artifact.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedOverworldRoute {
    region_slot: u8,
    town_slot: u8,
    dungeon_slot: u8,
    tiles: crate::world::tiles::TileGrid,
    town_anchor: crate::world::coordinates::TileCoord,
    dungeon_entrance: crate::world::coordinates::TileCoord,
}

impl GeneratedOverworldRoute {
    #[must_use]
    pub const fn region_slot(&self) -> u8 {
        self.region_slot
    }

    #[must_use]
    pub const fn town_slot(&self) -> u8 {
        self.town_slot
    }

    #[must_use]
    pub const fn dungeon_slot(&self) -> u8 {
        self.dungeon_slot
    }

    #[must_use]
    pub const fn tiles(&self) -> &crate::world::tiles::TileGrid {
        &self.tiles
    }

    #[must_use]
    pub const fn town_anchor(&self) -> crate::world::coordinates::TileCoord {
        self.town_anchor
    }

    #[must_use]
    pub const fn dungeon_entrance(&self) -> crate::world::coordinates::TileCoord {
        self.dungeon_entrance
    }

    #[must_use]
    pub fn has_walkable_route(&self) -> bool {
        has_walkable_path(&self.tiles, self.town_anchor, self.dungeon_entrance)
    }
}

/// One linked, deterministic world-route and first-dungeon-floor test artifact.
/// It is deliberately immutable and has no gameplay mutation or save contract.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedExpeditionPreview {
    master_seed: MasterSeed,
    semantic_slice: GeneratedWorldSlice,
    overworld: GeneratedOverworldRoute,
    dungeon: GeneratedDungeonFloor,
}

impl GeneratedExpeditionPreview {
    /// Exact root seed for this transient preview/session handoff. It is
    /// immutable generation identity, not a save implementation by itself.
    #[must_use]
    pub const fn master_seed(&self) -> MasterSeed {
        self.master_seed
    }

    #[must_use]
    pub const fn semantic_slice(&self) -> &GeneratedWorldSlice {
        &self.semantic_slice
    }

    #[must_use]
    pub const fn overworld(&self) -> &GeneratedOverworldRoute {
        &self.overworld
    }

    #[must_use]
    pub const fn dungeon(&self) -> &GeneratedDungeonFloor {
        &self.dungeon
    }

    /// Moves this immutable generated preview into the runtime-world input used
    /// by the bounded playable expedition session. The resulting value carries
    /// exact lineage but is not itself a persistence or save artifact.
    pub fn into_runtime_world(self) -> crate::world::world_state::GeneratedExpeditionWorld {
        let Self {
            master_seed,
            semantic_slice,
            overworld,
            dungeon,
        } = self;
        let (dungeon_tiles, dungeon_arrival, descent) = dungeon.into_layout();
        let floor_two = ValdothDungeonPreviewGenerator::default()
            .generate_floor(
                master_seed,
                semantic_slice.region_slot,
                2,
                semantic_slice.visual_requirement.id.clone(),
            )
            .expect("validated generated preview always has a second floor");
        let (floor_two_tiles, floor_two_arrival, floor_two_descent) = floor_two.into_layout();
        crate::world::world_state::GeneratedExpeditionWorld::new(
            master_seed,
            semantic_slice.region_slot,
            semantic_slice.visual_requirement.id.clone(),
            crate::world::world_state::ExpeditionGenerationLineage::new(
                semantic_slice.content_version,
                semantic_slice.generator_version,
                VALDOTH_EXPEDITION_PREVIEW_VERSION.to_owned(),
                crate::generation::dungeons::VALDOTH_DUNGEON_PREVIEW_VERSION.to_owned(),
            ),
            overworld.tiles,
            overworld.town_anchor,
            overworld.dungeon_entrance,
            dungeon_tiles,
            dungeon_arrival,
            descent,
        )
        .expect("validated generated preview always has floor anchors")
        .with_floor_two_layout(floor_two_tiles, floor_two_arrival, floor_two_descent)
        .expect("validated generated preview always has second-floor anchors")
    }

    /// Performs the generated-world handoff while preserving the selected,
    /// matched authored Floor 1 encounter plan. The plan is validated against
    /// this preview's dungeon slot before it reaches an active session.
    pub fn into_runtime_world_with_floor_one_encounter(
        self,
        encounter: crate::generation::dungeons::encounters::GeneratedDungeonEncounterPlan,
    ) -> Result<
        crate::world::world_state::GeneratedExpeditionWorld,
        crate::world::world_state::GeneratedWorldError,
    > {
        self.into_runtime_world()
            .with_floor_one_encounter(encounter)
    }
}

/// Errors raised while loading or composing the imported Valdoth content set.
#[derive(Debug)]
pub enum ValdothContentError {
    Io {
        path: PathBuf,
        source: std::io::Error,
    },
    Json {
        path: PathBuf,
        line: Option<usize>,
        source: serde_json::Error,
    },
    InvalidManifest {
        field: &'static str,
        detail: String,
    },
    UnexpectedManifestCount {
        field: &'static str,
        expected: u64,
        actual: u64,
    },
    DuplicateRecordId(String),
    UnexpectedRecordVersion {
        id: String,
        actual: String,
    },
    UnexpectedPass08RecordCount {
        actual: usize,
    },
    InvalidPoolCount {
        slot: u8,
        pool: &'static str,
        expected: usize,
        actual: usize,
    },
    InvalidRegionSlot(u8),
    MissingAudioFamily {
        requirement_id: String,
        family_id: String,
    },
    Stream(NamedStreamError),
}

impl fmt::Display for ValdothContentError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Io { path, source } => write!(formatter, "could not read {path:?}: {source}"),
            Self::Json { path, line, source } => match line {
                Some(line) => write!(formatter, "invalid JSON in {path:?}:{line}: {source}"),
                None => write!(formatter, "invalid JSON in {path:?}: {source}"),
            },
            Self::InvalidManifest { field, detail } => {
                write!(
                    formatter,
                    "invalid Valdoth package manifest field {field}: {detail}"
                )
            }
            Self::UnexpectedManifestCount {
                field,
                expected,
                actual,
            } => write!(
                formatter,
                "Valdoth package manifest {field} expected {expected}, found {actual}"
            ),
            Self::DuplicateRecordId(id) => write!(formatter, "duplicate Valdoth content ID: {id}"),
            Self::UnexpectedRecordVersion { id, actual } => write!(
                formatter,
                "Pass 08 record {id} uses {actual}, expected {VALDOTH_PACKAGE_ID}"
            ),
            Self::UnexpectedPass08RecordCount { actual } => write!(
                formatter,
                "Pass 08 shard count expected {VALDOTH_PASS08_RECORDS}, found {actual}"
            ),
            Self::InvalidPoolCount {
                slot,
                pool,
                expected,
                actual,
            } => write!(
                formatter,
                "Valdoth slot {slot:02} pool {pool} expected {expected}, found {actual}"
            ),
            Self::InvalidRegionSlot(slot) => {
                write!(
                    formatter,
                    "Valdoth region/town/Wound slot {slot} is outside 1..=25"
                )
            }
            Self::MissingAudioFamily {
                requirement_id,
                family_id,
            } => write!(
                formatter,
                "presentation requirement {requirement_id} references missing audio family {family_id}"
            ),
            Self::Stream(source) => write!(formatter, "could not derive Valdoth stream: {source}"),
        }
    }
}

impl Error for ValdothContentError {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        match self {
            Self::Io { source, .. } => Some(source),
            Self::Json { source, .. } => Some(source),
            Self::Stream(source) => Some(source),
            _ => None,
        }
    }
}

#[derive(Debug, Deserialize)]
struct PackageManifest {
    package_id: String,
    payload_directory: String,
    record_summary: PackageRecordSummary,
}

#[derive(Debug, Deserialize)]
struct PackageRecordSummary {
    jsonl_records: u64,
    unique_stable_ids: u64,
    record_types: BTreeMap<String, u64>,
}

#[derive(Debug, Deserialize)]
struct RawContentRecord {
    id: String,
    record_type: String,
    content_version: String,
    #[serde(default)]
    tags: Vec<String>,
    #[serde(default)]
    component_kind: Option<String>,
    #[serde(default)]
    requirement_kind: Option<String>,
    #[serde(default)]
    stage_kind: Option<String>,
    #[serde(default)]
    text: Option<String>,
    #[serde(default)]
    intent: Option<String>,
    #[serde(default)]
    selection_rule: Option<String>,
    #[serde(default)]
    audio_family_refs: Vec<String>,
    #[serde(default)]
    required_capabilities: Vec<String>,
}

impl RawContentRecord {
    fn excerpt(&self, kind: &str) -> ContentExcerpt {
        ContentExcerpt {
            id: self.id.clone(),
            kind: kind.to_owned(),
            prose: self
                .text
                .as_deref()
                .or(self.intent.as_deref())
                .or(self.selection_rule.as_deref())
                .unwrap_or_default()
                .to_owned(),
            audio_family_refs: self.audio_family_refs.clone(),
            required_capabilities: self.required_capabilities.clone(),
        }
    }
}

#[derive(Default)]
struct RegionPools {
    histories: Vec<ContentExcerpt>,
    rising_responses: Vec<ContentExcerpt>,
    visuals: Vec<ContentExcerpt>,
    local_audio: Vec<ContentExcerpt>,
    quest_consequences: Vec<ContentExcerpt>,
}

/// The validated semantic content needed by the first world-slice generator.
pub struct ValdothPass08Catalog {
    package_root: PathBuf,
    regions: BTreeMap<u8, RegionPools>,
    generic_audio_families: BTreeMap<String, ContentExcerpt>,
    loaded_ids: BTreeSet<String>,
    pass08_record_count: usize,
}

impl ValdothPass08Catalog {
    /// Returns the development path for the source-controlled Valdoth package.
    #[must_use]
    pub fn development_package_root() -> PathBuf {
        PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("content/valdoth")
    }

    /// Loads the source-controlled Valdoth package for development or tests.
    pub fn load_development() -> Result<Self, ValdothContentError> {
        Self::load_from(Self::development_package_root())
    }

    /// Loads and validates the Pass 08 slices needed by the first generator.
    pub fn load_from(package_root: impl AsRef<Path>) -> Result<Self, ValdothContentError> {
        let package_root = package_root.as_ref().to_path_buf();
        validate_valdoth_package_manifest(&package_root)?;

        let mut catalog = Self {
            package_root,
            regions: BTreeMap::new(),
            generic_audio_families: BTreeMap::new(),
            loaded_ids: BTreeSet::new(),
            pass08_record_count: 0,
        };
        for shard in [
            PASS08_WORLD_SHARD,
            PASS08_PRESENTATION_SHARD,
            PASS08_QUEST_SHARD,
        ] {
            catalog.pass08_record_count += catalog.load_shard(shard)?;
        }
        if catalog.pass08_record_count != VALDOTH_PASS08_RECORDS {
            return Err(ValdothContentError::UnexpectedPass08RecordCount {
                actual: catalog.pass08_record_count,
            });
        }
        catalog.sort_and_validate_pools()?;
        Ok(catalog)
    }

    /// Stable package identity carried into future generation/save manifests.
    #[must_use]
    pub const fn content_version(&self) -> &'static str {
        VALDOTH_PACKAGE_ID
    }

    /// Number of validated Pass 08 records indexed by this generator.
    #[must_use]
    pub const fn pass08_record_count(&self) -> usize {
        self.pass08_record_count
    }

    /// Returns the validated package root so sibling content consumers can
    /// load their own scoped records without duplicating a development path.
    #[must_use]
    pub fn package_root(&self) -> &Path {
        &self.package_root
    }

    /// Number of complete region/town/Wound triads available to the generator.
    #[must_use]
    pub fn region_count(&self) -> usize {
        self.regions.len()
    }

    /// Number of reusable semantic audio families available to local cues.
    #[must_use]
    pub fn generic_audio_family_count(&self) -> usize {
        self.generic_audio_families.len()
    }

    fn load_shard(&mut self, shard: &str) -> Result<usize, ValdothContentError> {
        let path = self.package_root.join(shard);
        let file = File::open(&path).map_err(|source| ValdothContentError::Io {
            path: path.clone(),
            source,
        })?;
        let mut records = 0;
        for (line_index, line) in BufReader::new(file).lines().enumerate() {
            let line_number = line_index + 1;
            let line = line.map_err(|source| ValdothContentError::Io {
                path: path.clone(),
                source,
            })?;
            if line.trim().is_empty() {
                continue;
            }
            let record: RawContentRecord =
                serde_json::from_str(&line).map_err(|source| ValdothContentError::Json {
                    path: path.clone(),
                    line: Some(line_number),
                    source,
                })?;
            if record.content_version != VALDOTH_PACKAGE_ID {
                return Err(ValdothContentError::UnexpectedRecordVersion {
                    id: record.id,
                    actual: record.content_version,
                });
            }
            self.add_record(record)?;
            records += 1;
        }
        Ok(records)
    }

    fn add_record(&mut self, record: RawContentRecord) -> Result<(), ValdothContentError> {
        if !self.loaded_ids.insert(record.id.clone()) {
            return Err(ValdothContentError::DuplicateRecordId(record.id));
        }
        match record.record_type.as_str() {
            "world_component" => match record.component_kind.as_deref() {
                Some("historical_event") | Some("rising_response") => {
                    let slot = slot_from_tags(&record.tags, "region").ok_or_else(|| {
                        ValdothContentError::InvalidManifest {
                            field: "world_component.tags",
                            detail: format!("{} is missing region.##", record.id),
                        }
                    })?;
                    let pools = self.regions.entry(slot).or_default();
                    if record.component_kind.as_deref() == Some("historical_event") {
                        pools.histories.push(record.excerpt("historical_event"));
                    } else {
                        pools
                            .rising_responses
                            .push(record.excerpt("rising_response"));
                    }
                }
                _ => {}
            },
            "presentation_requirement" => match record.requirement_kind.as_deref() {
                Some("audio_family") => {
                    let excerpt = record.excerpt("audio_family");
                    if self
                        .generic_audio_families
                        .insert(excerpt.id.clone(), excerpt)
                        .is_some()
                    {
                        return Err(ValdothContentError::DuplicateRecordId(record.id));
                    }
                }
                Some(kind) if kind.ends_with("_visual") => {
                    if let Some(slot) = slot_from_tags(&record.tags, "dungeon") {
                        self.regions
                            .entry(slot)
                            .or_default()
                            .visuals
                            .push(record.excerpt(kind));
                    }
                }
                Some(kind) if kind.ends_with("_audio") => {
                    if let Some(slot) = slot_from_tags(&record.tags, "dungeon") {
                        self.regions
                            .entry(slot)
                            .or_default()
                            .local_audio
                            .push(record.excerpt(kind));
                    }
                }
                _ => {}
            },
            "quest_component" => {
                let slot = slot_from_tags(&record.tags, "town").ok_or_else(|| {
                    ValdothContentError::InvalidManifest {
                        field: "quest_component.tags",
                        detail: format!("{} is missing town.##", record.id),
                    }
                })?;
                let kind = record.stage_kind.as_deref().unwrap_or("quest_component");
                self.regions
                    .entry(slot)
                    .or_default()
                    .quest_consequences
                    .push(record.excerpt(kind));
            }
            _ => {}
        }
        Ok(())
    }

    fn sort_and_validate_pools(&mut self) -> Result<(), ValdothContentError> {
        if self.regions.len() != 25 {
            return Err(ValdothContentError::InvalidPoolCount {
                slot: 0,
                pool: "region triads",
                expected: 25,
                actual: self.regions.len(),
            });
        }
        if self.generic_audio_families.len() != 200 {
            return Err(ValdothContentError::InvalidPoolCount {
                slot: 0,
                pool: "generic audio families",
                expected: 200,
                actual: self.generic_audio_families.len(),
            });
        }
        for slot in 1..=25 {
            let pools = self
                .regions
                .get_mut(&slot)
                .ok_or(ValdothContentError::InvalidRegionSlot(slot))?;
            sort_by_id(&mut pools.histories);
            sort_by_id(&mut pools.rising_responses);
            sort_by_id(&mut pools.visuals);
            sort_by_id(&mut pools.local_audio);
            sort_by_id(&mut pools.quest_consequences);
            validate_pool(slot, "historical events", 20, &pools.histories)?;
            validate_pool(slot, "Rising responses", 20, &pools.rising_responses)?;
            validate_pool(slot, "visual requirements", 80, &pools.visuals)?;
            validate_pool(slot, "local audio requirements", 32, &pools.local_audio)?;
            validate_pool(slot, "quest consequences", 80, &pools.quest_consequences)?;
        }
        Ok(())
    }

    fn pools_for(&self, slot: u8) -> Result<&RegionPools, ValdothContentError> {
        self.regions
            .get(&slot)
            .ok_or(ValdothContentError::InvalidRegionSlot(slot))
    }

    fn audio_family(&self, id: &str) -> Option<&ContentExcerpt> {
        self.generic_audio_families.get(id)
    }
}

/// Validates the shared Valdoth package manifest before a scoped catalog reads
/// any record shards. Individual catalog owners retain validation of their own
/// record schemas and cross-record references.
pub(crate) fn validate_valdoth_package_manifest(
    package_root: impl AsRef<Path>,
) -> Result<(), ValdothContentError> {
    let manifest_path = package_root.as_ref().join("valdoth_package_manifest.json");
    let manifest_text =
        std::fs::read_to_string(&manifest_path).map_err(|source| ValdothContentError::Io {
            path: manifest_path.clone(),
            source,
        })?;
    let manifest: PackageManifest =
        serde_json::from_str(&manifest_text).map_err(|source| ValdothContentError::Json {
            path: manifest_path,
            line: None,
            source,
        })?;
    validate_manifest(&manifest)
}

/// Composes a Valdoth world slice using independent named substreams.
#[derive(Default)]
pub struct ValdothWorldSliceGenerator;

impl ValdothWorldSliceGenerator {
    /// Generates semantic world, presentation, and quest selections for one
    /// matched region/town/Wound triad. All selected IDs are stable inputs to
    /// future persistent world state; prose/assets remain downstream concerns.
    pub fn generate(
        &self,
        catalog: &ValdothPass08Catalog,
        master_seed: MasterSeed,
        region_slot: u8,
    ) -> Result<GeneratedWorldSlice, ValdothContentError> {
        let pools = catalog.pools_for(region_slot)?;
        let historical_cause = select_from_pool(
            master_seed,
            StreamDomain::Narrative,
            "history",
            region_slot,
            &pools.histories,
        )?;
        let rising_response = select_from_pool(
            master_seed,
            StreamDomain::Narrative,
            "rising",
            region_slot,
            &pools.rising_responses,
        )?;
        let visual_requirement = select_from_pool(
            master_seed,
            StreamDomain::Custom("presentation"),
            "visual",
            region_slot,
            &pools.visuals,
        )?;
        let audio_requirement = select_from_pool(
            master_seed,
            StreamDomain::Custom("presentation"),
            "audio",
            region_slot,
            &pools.local_audio,
        )?;
        let audio_family_id = audio_requirement.audio_family_refs.first().ok_or_else(|| {
            ValdothContentError::MissingAudioFamily {
                requirement_id: audio_requirement.id.clone(),
                family_id: "<missing reference>".to_owned(),
            }
        })?;
        let audio_family = catalog
            .audio_family(audio_family_id)
            .cloned()
            .ok_or_else(|| ValdothContentError::MissingAudioFamily {
                requirement_id: audio_requirement.id.clone(),
                family_id: audio_family_id.clone(),
            })?;
        let quest_consequence = select_from_pool(
            master_seed,
            StreamDomain::Custom("quest.consequence"),
            "consequence",
            region_slot,
            &pools.quest_consequences,
        )?;

        Ok(GeneratedWorldSlice {
            content_version: catalog.content_version().to_owned(),
            generator_version: VALDOTH_WORLD_SLICE_GENERATOR_VERSION.to_owned(),
            region_slot,
            town_slot: region_slot,
            wound_slot: region_slot,
            historical_cause,
            rising_response,
            visual_requirement,
            audio_requirement,
            audio_family,
            quest_consequence,
        })
    }
}

/// The bounded dimensions of the visual overworld-route preview.
pub const OVERWORLD_PREVIEW_WIDTH_TILES: i32 = 40;
/// The bounded dimensions of the visual overworld-route preview.
pub const OVERWORLD_PREVIEW_HEIGHT_TILES: i32 = 24;

/// Failure while generating the preview's diagnostic overworld route.
#[derive(Debug)]
pub enum OverworldRouteError {
    InvalidRegionSlot(u8),
    TileGrid(crate::world::tiles::TileGridError),
    Stream(NamedStreamError),
    Random(DeterministicRngError),
}

impl fmt::Display for OverworldRouteError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidRegionSlot(slot) => {
                write!(
                    formatter,
                    "overworld preview region slot {slot} is outside 1..=25"
                )
            }
            Self::TileGrid(error) => write!(
                formatter,
                "could not allocate overworld preview grid: {error}"
            ),
            Self::Stream(error) => write!(
                formatter,
                "could not derive overworld preview stream: {error}"
            ),
            Self::Random(error) => write!(
                formatter,
                "could not sample overworld preview route: {error}"
            ),
        }
    }
}

impl Error for OverworldRouteError {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        match self {
            Self::TileGrid(error) => Some(error),
            Self::Stream(error) => Some(error),
            Self::Random(error) => Some(error),
            Self::InvalidRegionSlot(_) => None,
        }
    }
}

impl From<crate::world::tiles::TileGridError> for OverworldRouteError {
    fn from(error: crate::world::tiles::TileGridError) -> Self {
        Self::TileGrid(error)
    }
}

impl From<NamedStreamError> for OverworldRouteError {
    fn from(error: NamedStreamError) -> Self {
        Self::Stream(error)
    }
}

impl From<DeterministicRngError> for OverworldRouteError {
    fn from(error: DeterministicRngError) -> Self {
        Self::Random(error)
    }
}

/// Failure while assembling the linked generated-expedition preview.
#[derive(Debug)]
pub enum ExpeditionPreviewError {
    Content(ValdothContentError),
    Overworld(OverworldRouteError),
    Dungeon(DungeonPreviewError),
}

impl fmt::Display for ExpeditionPreviewError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Content(error) => write!(
                formatter,
                "could not select Valdoth world semantics: {error}"
            ),
            Self::Overworld(error) => write!(
                formatter,
                "could not generate Valdoth overworld route: {error}"
            ),
            Self::Dungeon(error) => write!(
                formatter,
                "could not generate Valdoth dungeon floor: {error}"
            ),
        }
    }
}

impl Error for ExpeditionPreviewError {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        match self {
            Self::Content(error) => Some(error),
            Self::Overworld(error) => Some(error),
            Self::Dungeon(error) => Some(error),
        }
    }
}

impl From<ValdothContentError> for ExpeditionPreviewError {
    fn from(error: ValdothContentError) -> Self {
        Self::Content(error)
    }
}

impl From<OverworldRouteError> for ExpeditionPreviewError {
    fn from(error: OverworldRouteError) -> Self {
        Self::Overworld(error)
    }
}

impl From<DungeonPreviewError> for ExpeditionPreviewError {
    fn from(error: DungeonPreviewError) -> Self {
        Self::Dungeon(error)
    }
}

/// Produces a deterministic inspection artifact for one region/town/Great
/// Wound. It is intentionally not a save-generating or gameplay-start API.
#[derive(Default)]
pub struct ValdothExpeditionPreviewGenerator;

impl ValdothExpeditionPreviewGenerator {
    pub fn generate(
        &self,
        catalog: &ValdothPass08Catalog,
        master_seed: MasterSeed,
        region_slot: u8,
    ) -> Result<GeneratedExpeditionPreview, ExpeditionPreviewError> {
        let semantic_slice =
            ValdothWorldSliceGenerator::default().generate(catalog, master_seed, region_slot)?;
        let overworld = generate_overworld_route(master_seed, region_slot)?;
        let dungeon = ValdothDungeonPreviewGenerator::default().generate_first_floor(
            master_seed,
            region_slot,
            semantic_slice.visual_requirement.id.clone(),
        )?;

        Ok(GeneratedExpeditionPreview {
            master_seed,
            semantic_slice,
            overworld,
            dungeon,
        })
    }
}

fn generate_overworld_route(
    master_seed: MasterSeed,
    region_slot: u8,
) -> Result<GeneratedOverworldRoute, OverworldRouteError> {
    if !(1..=25).contains(&region_slot) {
        return Err(OverworldRouteError::InvalidRegionSlot(region_slot));
    }
    let identity = [
        Text("valdoth"),
        Text("route_preview"),
        Number(u64::from(region_slot)),
    ];
    let mut stream = derive_rng(
        master_seed,
        NamedStream::new(
            StreamDomain::Overworld,
            VALDOTH_EXPEDITION_PREVIEW_VERSION,
            &identity,
        ),
    )?;
    let mut tiles = crate::world::tiles::TileGrid::filled(
        OVERWORLD_PREVIEW_WIDTH_TILES,
        OVERWORLD_PREVIEW_HEIGHT_TILES,
        crate::world::tiles::TileKind::Wall,
    )?;
    let town_y = 5 + sample_preview_i32(&mut stream, 14)?;
    let entrance_y = 5 + sample_preview_i32(&mut stream, 14)?;
    let bend_x = 15 + sample_preview_i32(&mut stream, 11)?;
    let town_anchor = crate::world::coordinates::TileCoord::new(4, town_y);
    let dungeon_entrance = crate::world::coordinates::TileCoord::new(35, entrance_y);

    carve_square(&mut tiles, town_anchor, 2);
    carve_square(&mut tiles, dungeon_entrance, 2);
    carve_horizontal(&mut tiles, town_anchor.x(), bend_x, town_anchor.y());
    carve_vertical(&mut tiles, town_anchor.y(), dungeon_entrance.y(), bend_x);
    carve_horizontal(
        &mut tiles,
        bend_x,
        dungeon_entrance.x(),
        dungeon_entrance.y(),
    );
    debug_assert!(has_walkable_path(&tiles, town_anchor, dungeon_entrance));

    Ok(GeneratedOverworldRoute {
        region_slot,
        town_slot: region_slot,
        dungeon_slot: region_slot,
        tiles,
        town_anchor,
        dungeon_entrance,
    })
}

fn sample_preview_i32(
    stream: &mut crate::generation::deterministic_rng::Xoshiro256PlusPlus,
    exclusive_upper_bound: u64,
) -> Result<i32, OverworldRouteError> {
    Ok(stream.next_bounded_u64(exclusive_upper_bound)? as i32)
}

fn carve_square(
    tiles: &mut crate::world::tiles::TileGrid,
    center: crate::world::coordinates::TileCoord,
    radius: i32,
) {
    for y in center.y() - radius..=center.y() + radius {
        for x in center.x() - radius..=center.x() + radius {
            carve_floor(tiles, crate::world::coordinates::TileCoord::new(x, y));
        }
    }
}

fn carve_horizontal(tiles: &mut crate::world::tiles::TileGrid, from_x: i32, to_x: i32, y: i32) {
    for x in from_x.min(to_x)..=from_x.max(to_x) {
        for offset in -2..=2 {
            carve_floor(
                tiles,
                crate::world::coordinates::TileCoord::new(x, y + offset),
            );
        }
    }
}

fn carve_vertical(tiles: &mut crate::world::tiles::TileGrid, from_y: i32, to_y: i32, x: i32) {
    for y in from_y.min(to_y)..=from_y.max(to_y) {
        for offset in -2..=2 {
            carve_floor(
                tiles,
                crate::world::coordinates::TileCoord::new(x + offset, y),
            );
        }
    }
}

fn carve_floor(
    tiles: &mut crate::world::tiles::TileGrid,
    tile: crate::world::coordinates::TileCoord,
) {
    let replaced = tiles.set_tile_kind(tile, crate::world::tiles::TileKind::Floor);
    debug_assert!(replaced);
}

fn has_walkable_path(
    tiles: &crate::world::tiles::TileGrid,
    start: crate::world::coordinates::TileCoord,
    goal: crate::world::coordinates::TileCoord,
) -> bool {
    use crate::world::{coordinates::TileCoord, tiles::TileKind};

    if tiles.tile_kind(start) != Some(TileKind::Floor)
        || tiles.tile_kind(goal) != Some(TileKind::Floor)
    {
        return false;
    }
    let width = tiles.width_tiles() as usize;
    let height = tiles.height_tiles() as usize;
    let mut visited = vec![false; width * height];
    let mut frontier = VecDeque::from([start]);
    while let Some(tile) = frontier.pop_front() {
        if tile == goal {
            return true;
        }
        let index = tile.y() as usize * width + tile.x() as usize;
        if visited[index] {
            continue;
        }
        visited[index] = true;
        for (delta_x, delta_y) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
            let next = TileCoord::new(tile.x() + delta_x, tile.y() + delta_y);
            if next.x() >= 0
                && next.y() >= 0
                && next.x() < width as i32
                && next.y() < height as i32
                && tiles.tile_kind(next) == Some(TileKind::Floor)
            {
                frontier.push_back(next);
            }
        }
    }
    false
}

fn validate_manifest(manifest: &PackageManifest) -> Result<(), ValdothContentError> {
    if manifest.package_id != VALDOTH_PACKAGE_ID {
        return Err(ValdothContentError::InvalidManifest {
            field: "package_id",
            detail: format!(
                "expected {VALDOTH_PACKAGE_ID}, found {}",
                manifest.package_id
            ),
        });
    }
    if manifest.payload_directory != "valdoth_payload" {
        return Err(ValdothContentError::InvalidManifest {
            field: "payload_directory",
            detail: format!(
                "expected valdoth_payload, found {}",
                manifest.payload_directory
            ),
        });
    }
    validate_manifest_count(
        "record_summary.jsonl_records",
        VALDOTH_TOTAL_RECORDS,
        manifest.record_summary.jsonl_records,
    )?;
    validate_manifest_count(
        "record_summary.unique_stable_ids",
        VALDOTH_TOTAL_RECORDS,
        manifest.record_summary.unique_stable_ids,
    )?;
    for (record_type, expected) in [
        ("world_component", 8_000),
        ("presentation_requirement", 3_001),
        ("quest_component", 10_001),
    ] {
        let actual = manifest
            .record_summary
            .record_types
            .get(record_type)
            .copied()
            .unwrap_or_default();
        validate_manifest_count(record_type, expected, actual)?;
    }
    Ok(())
}

fn validate_manifest_count(
    field: &'static str,
    expected: u64,
    actual: u64,
) -> Result<(), ValdothContentError> {
    if actual == expected {
        Ok(())
    } else {
        Err(ValdothContentError::UnexpectedManifestCount {
            field,
            expected,
            actual,
        })
    }
}

fn slot_from_tags(tags: &[String], scope: &str) -> Option<u8> {
    let prefix = format!("{scope}.");
    tags.iter().find_map(|tag| {
        tag.strip_prefix(&prefix)
            .and_then(|value| value.parse::<u8>().ok())
            .filter(|slot| (1..=25).contains(slot))
    })
}

fn sort_by_id(pool: &mut [ContentExcerpt]) {
    pool.sort_unstable_by(|left, right| left.id.cmp(&right.id));
}

fn validate_pool(
    slot: u8,
    pool: &'static str,
    expected: usize,
    values: &[ContentExcerpt],
) -> Result<(), ValdothContentError> {
    if values.len() == expected {
        Ok(())
    } else {
        Err(ValdothContentError::InvalidPoolCount {
            slot,
            pool,
            expected,
            actual: values.len(),
        })
    }
}

fn select_from_pool(
    master_seed: MasterSeed,
    domain: StreamDomain<'static>,
    selection_kind: &'static str,
    region_slot: u8,
    pool: &[ContentExcerpt],
) -> Result<ContentExcerpt, ValdothContentError> {
    let identity = [
        Text("valdoth"),
        Text(selection_kind),
        Number(u64::from(region_slot)),
    ];
    let mut stream = derive_rng(
        master_seed,
        NamedStream::new(domain, VALDOTH_WORLD_SLICE_GENERATOR_VERSION, &identity),
    )
    .map_err(ValdothContentError::Stream)?;
    let index = stream
        .next_bounded_u64(pool.len() as u64)
        .expect("validated Valdoth pools are never empty") as usize;
    Ok(pool[index].clone())
}

#[cfg(test)]
mod tests {
    use super::{ValdothPass08Catalog, ValdothWorldSliceGenerator};
    use crate::generation::master_seed::MasterSeed;

    #[test]
    fn development_catalog_has_the_declared_pass08_shape() {
        let catalog = ValdothPass08Catalog::load_development().unwrap();
        assert_eq!(catalog.pass08_record_count(), 10_000);
        assert_eq!(catalog.region_count(), 25);
        assert_eq!(catalog.generic_audio_family_count(), 200);
    }

    #[test]
    fn same_seed_and_region_reproduce_the_same_slice() {
        let catalog = ValdothPass08Catalog::load_development().unwrap();
        let generator = ValdothWorldSliceGenerator;
        let seed = MasterSeed::from_bytes([0x5c; 32]);
        assert_eq!(
            generator.generate(&catalog, seed, 1).unwrap(),
            generator.generate(&catalog, seed, 1).unwrap()
        );
    }
}
