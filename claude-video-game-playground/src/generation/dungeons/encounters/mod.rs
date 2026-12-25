//! Deterministic selection of authored Valdoth dungeon encounters.
//!
//! This owner turns validated authored encounter packages, enemy archetypes,
//! and item definitions into an immutable Floor 1 encounter plan. It does not
//! spawn actors, assign combat numbers, resolve attacks, create item instances,
//! or load presentation assets.

pub mod combat_intent;

use std::{
    collections::{BTreeMap, BTreeSet},
    error::Error,
    fmt,
    fs::File,
    io::{BufRead, BufReader},
    path::{Path, PathBuf},
};

use serde::Deserialize;

use crate::{
    enemies::{
        archetypes::EnemyArchetypeDefinition, behaviors::EnemyBehaviorDefinition,
        difficulty::EnemyDifficultyProfileDefinition,
    },
    generation::{
        deterministic_rng::{DeterministicRngError, Xoshiro256PlusPlus},
        master_seed::MasterSeed,
        overworld::{ValdothContentError, validate_valdoth_package_manifest},
        rng_streams::{NamedStream, NamedStreamError, StreamDomain, derive_rng},
        stream_derivation::StreamIdentityPart::{Number, Text},
    },
    items::definitions::ItemDefinition,
};

/// Frozen version of the authored dungeon-encounter selection algorithm.
pub const VALDOTH_DUNGEON_ENCOUNTER_PLAN_VERSION: &str = "valdoth-dungeon-encounter-plan-v1";
/// Source version for the authored tactical ecology and enemy records.
pub const VALDOTH_TACTICAL_ECOLOGY_CONTENT_VERSION: &str = "valdoth.content.0_7_0";
/// Source version for the authored immutable item-definition records.
pub const VALDOTH_ITEM_DEFINITIONS_CONTENT_VERSION: &str = "valdoth.content.0_5_0";

const ENEMY_ARCHETYPE_SHARD: &str = "valdoth_payload/compiled_library/enemy/archetypes/pass_06_enemy_archetypes_valdoth_content_0_7_0.jsonl";
const ENEMY_BEHAVIOR_SHARD: &str = "valdoth_payload/compiled_library/enemy/behaviors/pass_06_enemy_behaviors_valdoth_content_0_7_0.jsonl";
const ENEMY_DIFFICULTY_PROFILE_SHARD: &str = "valdoth_payload/compiled_library/enemy/difficulty_profiles/pass_06_difficulty_profiles_valdoth_content_0_7_0.jsonl";
const ITEM_DEFINITION_SHARD: &str =
    "valdoth_payload/compiled_library/item/pass_04_item_definitions_valdoth_content_0_5_0.jsonl";
const AUTHORED_WEIGHT_SCALE: u64 = 1_000_000;

/// One selected authored enemy family within an immutable encounter plan.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedEncounterEnemy {
    family_ref: String,
    archetype_id: String,
    role: String,
    behavior_refs: Vec<String>,
    presentation_requirement_ids: Vec<String>,
}

impl GeneratedEncounterEnemy {
    #[must_use]
    pub fn family_ref(&self) -> &str {
        &self.family_ref
    }

    #[must_use]
    pub fn archetype_id(&self) -> &str {
        &self.archetype_id
    }

    #[must_use]
    pub fn role(&self) -> &str {
        &self.role
    }

    #[must_use]
    pub fn behavior_refs(&self) -> &[String] {
        &self.behavior_refs
    }

    #[must_use]
    pub fn presentation_requirement_ids(&self) -> &[String] {
        &self.presentation_requirement_ids
    }
}

/// One selected immutable item definition eligible as authored encounter loot.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedEncounterLoot {
    source: GeneratedEncounterLootSource,
    item_definition_id: String,
    category: String,
    display_name_seed: String,
    rarity_ref: String,
    presentation_requirement_ids: Vec<String>,
}

impl GeneratedEncounterLoot {
    #[must_use]
    pub const fn source(&self) -> GeneratedEncounterLootSource {
        self.source
    }

    #[must_use]
    pub fn item_definition_id(&self) -> &str {
        &self.item_definition_id
    }

    #[must_use]
    pub fn category(&self) -> &str {
        &self.category
    }

    #[must_use]
    pub fn display_name_seed(&self) -> &str {
        &self.display_name_seed
    }

    #[must_use]
    pub fn rarity_ref(&self) -> &str {
        &self.rarity_ref
    }

    #[must_use]
    pub fn presentation_requirement_ids(&self) -> &[String] {
        &self.presentation_requirement_ids
    }
}

/// Why the encounter plan selected its authored loot definition.
///
/// A contextual selection is used only when the selected enemy's authored
/// loot-hook definitions are outside the current floor band. That keeps the
/// plan depth-valid without treating an invalid hook as a valid drop.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum GeneratedEncounterLootSource {
    EnemyArchetypeLootHook,
    DungeonSlotDepthContext,
}

/// Deterministic encounter composition selected from authored Valdoth records.
///
/// The plan is a content binding for future actor and item-instance systems.
/// It does not assert that any enemy has yet been spawned or any item dropped.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedDungeonEncounterPlan {
    generator_version: String,
    content_versions: Vec<String>,
    dungeon_slot: u8,
    floor_number: u16,
    encounter_package_id: String,
    mechanic_refs: Vec<String>,
    counterplay: String,
    fairness_rules: Vec<String>,
    enemies: Vec<GeneratedEncounterEnemy>,
    loot: GeneratedEncounterLoot,
}

impl GeneratedDungeonEncounterPlan {
    #[must_use]
    pub fn generator_version(&self) -> &str {
        &self.generator_version
    }

    #[must_use]
    pub fn content_versions(&self) -> &[String] {
        &self.content_versions
    }

    #[must_use]
    pub const fn dungeon_slot(&self) -> u8 {
        self.dungeon_slot
    }

    #[must_use]
    pub const fn floor_number(&self) -> u16 {
        self.floor_number
    }

    #[must_use]
    pub fn encounter_package_id(&self) -> &str {
        &self.encounter_package_id
    }

    #[must_use]
    pub fn mechanic_refs(&self) -> &[String] {
        &self.mechanic_refs
    }

    #[must_use]
    pub fn counterplay(&self) -> &str {
        &self.counterplay
    }

    #[must_use]
    pub fn fairness_rules(&self) -> &[String] {
        &self.fairness_rules
    }

    #[must_use]
    pub fn enemies(&self) -> &[GeneratedEncounterEnemy] {
        &self.enemies
    }

    #[must_use]
    pub const fn loot(&self) -> &GeneratedEncounterLoot {
        &self.loot
    }
}

#[derive(Clone, Debug)]
struct EncounterPackageDefinition {
    id: String,
    dungeon_slot: u8,
    floor_min: u16,
    floor_max: u16,
    weight_micros: u64,
    enemy_family_refs: Vec<String>,
    mechanic_refs: Vec<String>,
    counterplay: String,
    fairness_rules: Vec<String>,
}

impl EncounterPackageDefinition {
    fn supports(&self, dungeon_slot: u8, floor_number: u16) -> bool {
        self.dungeon_slot == dungeon_slot
            && (self.floor_min..=self.floor_max).contains(&floor_number)
    }
}

/// Validated authored content required by the first dungeon-encounter pass.
pub struct ValdothEncounterCatalog {
    package_root: PathBuf,
    encounter_packages: BTreeMap<u8, Vec<EncounterPackageDefinition>>,
    enemy_archetypes: Vec<EnemyArchetypeDefinition>,
    enemy_behaviors: BTreeMap<String, EnemyBehaviorDefinition>,
    difficulty_profiles: BTreeMap<u8, Vec<EnemyDifficultyProfileDefinition>>,
    item_definitions: BTreeMap<String, ItemDefinition>,
}

impl ValdothEncounterCatalog {
    /// Returns the source-controlled package path used by development builds.
    #[must_use]
    pub fn development_package_root() -> PathBuf {
        PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("content/valdoth")
    }

    /// Loads authored tactical records from the source-controlled package.
    ///
    /// This owner first validates the shared package manifest, then validates
    /// every record it consumes and every cross-record enemy-to-item reference
    /// needed by the plan. Production composition additionally loads
    /// `ValdothPass08Catalog` for the world-slice records it owns.
    pub fn load_development() -> Result<Self, ValdothEncounterError> {
        Self::load_from(Self::development_package_root())
    }

    /// Loads and validates the encounter-specific authored content shards.
    pub fn load_from(package_root: impl AsRef<Path>) -> Result<Self, ValdothEncounterError> {
        let package_root = package_root.as_ref().to_path_buf();
        validate_valdoth_package_manifest(&package_root)
            .map_err(ValdothEncounterError::PackageManifest)?;
        let mut catalog = Self {
            package_root,
            encounter_packages: BTreeMap::new(),
            enemy_archetypes: Vec::new(),
            enemy_behaviors: BTreeMap::new(),
            difficulty_profiles: BTreeMap::new(),
            item_definitions: BTreeMap::new(),
        };
        let mut loaded_ids = BTreeSet::new();
        for dungeon_slot in 1..=25 {
            catalog.load_encounter_shard(dungeon_slot, &mut loaded_ids)?;
        }
        catalog.load_enemy_archetypes(&mut loaded_ids)?;
        catalog.load_enemy_behaviors(&mut loaded_ids)?;
        catalog.load_difficulty_profiles(&mut loaded_ids)?;
        catalog.load_item_definitions(&mut loaded_ids)?;
        catalog.sort_and_validate()?;
        Ok(catalog)
    }

    #[must_use]
    pub fn package_root(&self) -> &Path {
        &self.package_root
    }

    #[must_use]
    pub fn encounter_package_count(&self) -> usize {
        self.encounter_packages.values().map(Vec::len).sum()
    }

    #[must_use]
    pub const fn enemy_archetype_count(&self) -> usize {
        self.enemy_archetypes.len()
    }

    #[must_use]
    pub fn enemy_behavior_count(&self) -> usize {
        self.enemy_behaviors.len()
    }

    #[must_use]
    pub fn difficulty_profile_count(&self) -> usize {
        self.difficulty_profiles.values().map(Vec::len).sum()
    }

    #[must_use]
    pub fn item_definition_count(&self) -> usize {
        self.item_definitions.len()
    }

    fn load_encounter_shard(
        &mut self,
        expected_dungeon_slot: u8,
        loaded_ids: &mut BTreeSet<String>,
    ) -> Result<(), ValdothEncounterError> {
        let path = self.package_root.join(format!(
            "valdoth_payload/compiled_library/dungeons/dungeon_{expected_dungeon_slot:02}/local_vocabulary/pass_06_tactical_ecology_valdoth_content_0_7_0.jsonl"
        ));
        let file = File::open(&path).map_err(|source| ValdothEncounterError::Io {
            path: path.clone(),
            source,
        })?;
        for (line_index, line) in BufReader::new(file).lines().enumerate() {
            let line_number = line_index + 1;
            let line = line.map_err(|source| ValdothEncounterError::Io {
                path: path.clone(),
                source,
            })?;
            if line.trim().is_empty() {
                continue;
            }
            let header: RawRecordHeader =
                serde_json::from_str(&line).map_err(|source| ValdothEncounterError::Json {
                    path: path.clone(),
                    line: line_number,
                    source,
                })?;
            if header.record_type != "dungeon_component"
                || header.component_kind.as_deref() != Some("encounter_package")
            {
                continue;
            }
            let record: RawEncounterPackage =
                serde_json::from_str(&line).map_err(|source| ValdothEncounterError::Json {
                    path: path.clone(),
                    line: line_number,
                    source,
                })?;
            validate_unique_id(loaded_ids, &record.id)?;
            validate_record_version(
                &record.id,
                &record.content_version,
                VALDOTH_TACTICAL_ECOLOGY_CONTENT_VERSION,
            )?;
            if record.dungeon_slot != expected_dungeon_slot {
                return Err(ValdothEncounterError::InvalidRecord {
                    id: record.id,
                    detail: format!(
                        "shard dungeon slot {expected_dungeon_slot} disagrees with record slot {}",
                        record.dungeon_slot
                    ),
                });
            }
            let weight_micros = parse_positive_weight(&record.id, &record.weight)?;
            let definition = EncounterPackageDefinition {
                id: record.id,
                dungeon_slot: record.dungeon_slot,
                floor_min: record.floor_min,
                floor_max: record.floor_max,
                weight_micros,
                enemy_family_refs: record.enemy_family_refs,
                mechanic_refs: record.mechanic_refs,
                counterplay: record.counterplay,
                fairness_rules: record.fairness,
            };
            validate_encounter_package(&definition)?;
            if !record.deprecated {
                self.encounter_packages
                    .entry(expected_dungeon_slot)
                    .or_default()
                    .push(definition);
            }
        }
        Ok(())
    }

    fn load_enemy_archetypes(
        &mut self,
        loaded_ids: &mut BTreeSet<String>,
    ) -> Result<(), ValdothEncounterError> {
        let path = self.package_root.join(ENEMY_ARCHETYPE_SHARD);
        let file = File::open(&path).map_err(|source| ValdothEncounterError::Io {
            path: path.clone(),
            source,
        })?;
        for (line_index, line) in BufReader::new(file).lines().enumerate() {
            let line_number = line_index + 1;
            let line = line.map_err(|source| ValdothEncounterError::Io {
                path: path.clone(),
                source,
            })?;
            if line.trim().is_empty() {
                continue;
            }
            let record: RawEnemyArchetype =
                serde_json::from_str(&line).map_err(|source| ValdothEncounterError::Json {
                    path: path.clone(),
                    line: line_number,
                    source,
                })?;
            validate_unique_id(loaded_ids, &record.id)?;
            validate_record_version(
                &record.id,
                &record.content_version,
                VALDOTH_TACTICAL_ECOLOGY_CONTENT_VERSION,
            )?;
            if record.record_type != "enemy_archetype" {
                return Err(ValdothEncounterError::InvalidRecord {
                    id: record.id,
                    detail: "expected enemy_archetype".to_owned(),
                });
            }
            let dungeon_slots = parse_dungeon_slots(&record.id, &record.dungeon_tags)?;
            let family_refs = record
                .tags
                .iter()
                .filter(|tag| tag.starts_with("enemy.family."))
                .cloned()
                .collect::<Vec<_>>();
            let weight_micros = parse_positive_weight(&record.id, &record.weight)?;
            let definition = EnemyArchetypeDefinition::from_authored_record(
                record.id,
                dungeon_slots,
                record.floor_min,
                record.floor_max,
                weight_micros,
                family_refs,
                record.role,
                record.behavior_refs,
                record.loot_hook_refs,
                record.presentation_requirements,
            );
            validate_enemy_archetype(&definition)?;
            if !record.deprecated {
                self.enemy_archetypes.push(definition);
            }
        }
        Ok(())
    }

    fn load_item_definitions(
        &mut self,
        loaded_ids: &mut BTreeSet<String>,
    ) -> Result<(), ValdothEncounterError> {
        let path = self.package_root.join(ITEM_DEFINITION_SHARD);
        let file = File::open(&path).map_err(|source| ValdothEncounterError::Io {
            path: path.clone(),
            source,
        })?;
        for (line_index, line) in BufReader::new(file).lines().enumerate() {
            let line_number = line_index + 1;
            let line = line.map_err(|source| ValdothEncounterError::Io {
                path: path.clone(),
                source,
            })?;
            if line.trim().is_empty() {
                continue;
            }
            let record: RawItemDefinition =
                serde_json::from_str(&line).map_err(|source| ValdothEncounterError::Json {
                    path: path.clone(),
                    line: line_number,
                    source,
                })?;
            validate_unique_id(loaded_ids, &record.id)?;
            validate_record_version(
                &record.id,
                &record.content_version,
                VALDOTH_ITEM_DEFINITIONS_CONTENT_VERSION,
            )?;
            if record.record_type != "item_definition" {
                return Err(ValdothEncounterError::InvalidRecord {
                    id: record.id,
                    detail: "expected item_definition".to_owned(),
                });
            }
            let record_id = record.id.clone();
            let dungeon_slots = parse_dungeon_slots(&record_id, &record.tags)?;
            let weight_micros = parse_positive_weight(&record_id, &record.weight)?;
            let definition = ItemDefinition::from_authored_record(
                record.id,
                dungeon_slots,
                record.depth_profile.floors[0],
                record.depth_profile.floors[1],
                weight_micros,
                record.category,
                record.display_name_seed,
                record.rarity_ref,
                record.presentation_requirements,
            );
            validate_item_definition(&definition)?;
            if !record.deprecated
                && self
                    .item_definitions
                    .insert(definition.id().to_owned(), definition)
                    .is_some()
            {
                return Err(ValdothEncounterError::DuplicateRecordId(record_id));
            }
        }
        Ok(())
    }

    fn load_enemy_behaviors(
        &mut self,
        loaded_ids: &mut BTreeSet<String>,
    ) -> Result<(), ValdothEncounterError> {
        let path = self.package_root.join(ENEMY_BEHAVIOR_SHARD);
        let file = File::open(&path).map_err(|source| ValdothEncounterError::Io {
            path: path.clone(),
            source,
        })?;
        for (line_index, line) in BufReader::new(file).lines().enumerate() {
            let line_number = line_index + 1;
            let line = line.map_err(|source| ValdothEncounterError::Io {
                path: path.clone(),
                source,
            })?;
            if line.trim().is_empty() {
                continue;
            }
            let record: RawEnemyBehavior =
                serde_json::from_str(&line).map_err(|source| ValdothEncounterError::Json {
                    path: path.clone(),
                    line: line_number,
                    source,
                })?;
            validate_unique_id(loaded_ids, &record.id)?;
            validate_record_version(
                &record.id,
                &record.content_version,
                VALDOTH_TACTICAL_ECOLOGY_CONTENT_VERSION,
            )?;
            if record.record_type != "enemy_behavior" {
                return Err(ValdothEncounterError::InvalidRecord {
                    id: record.id,
                    detail: "expected enemy_behavior".to_owned(),
                });
            }
            let record_id = record.id.clone();
            let definition = EnemyBehaviorDefinition::from_authored_record(
                record.id,
                parse_dungeon_slots(&record_id, &record.tags)?,
                record.compatible_roles,
                record.behavior_kind,
                record.telegraph,
                record.counterplay,
                parse_positive_weight(&record_id, &record.difficulty_cost)?,
                record.epoch_affinity,
            );
            validate_enemy_behavior(&definition)?;
            if !record.deprecated
                && self
                    .enemy_behaviors
                    .insert(definition.id().to_owned(), definition)
                    .is_some()
            {
                return Err(ValdothEncounterError::DuplicateRecordId(record_id));
            }
        }
        Ok(())
    }

    fn load_difficulty_profiles(
        &mut self,
        loaded_ids: &mut BTreeSet<String>,
    ) -> Result<(), ValdothEncounterError> {
        let path = self.package_root.join(ENEMY_DIFFICULTY_PROFILE_SHARD);
        let file = File::open(&path).map_err(|source| ValdothEncounterError::Io {
            path: path.clone(),
            source,
        })?;
        for (line_index, line) in BufReader::new(file).lines().enumerate() {
            let line_number = line_index + 1;
            let line = line.map_err(|source| ValdothEncounterError::Io {
                path: path.clone(),
                source,
            })?;
            if line.trim().is_empty() {
                continue;
            }
            let record: RawEnemyDifficultyProfile =
                serde_json::from_str(&line).map_err(|source| ValdothEncounterError::Json {
                    path: path.clone(),
                    line: line_number,
                    source,
                })?;
            validate_unique_id(loaded_ids, &record.id)?;
            validate_record_version(
                &record.id,
                &record.content_version,
                VALDOTH_TACTICAL_ECOLOGY_CONTENT_VERSION,
            )?;
            if record.record_type != "enemy_difficulty_profile" {
                return Err(ValdothEncounterError::InvalidRecord {
                    id: record.id,
                    detail: "expected enemy_difficulty_profile".to_owned(),
                });
            }
            let record_id = record.id.clone();
            let (epoch_min, epoch_max) = parse_epoch_range(&record_id, &record.variation_tags)?;
            let dungeon_slots = parse_dungeon_slots(&record_id, &record.tags)?;
            let definition = EnemyDifficultyProfileDefinition::from_authored_record(
                record.id,
                dungeon_slots.clone(),
                epoch_min,
                epoch_max,
                parse_positive_weight(&record_id, &record.budget)?,
                record.pressure_tags,
                record.design_note,
                parse_positive_weight(&record_id, &record.weight)?,
            );
            validate_difficulty_profile(&definition)?;
            if !record.deprecated {
                for dungeon_slot in dungeon_slots {
                    self.difficulty_profiles
                        .entry(dungeon_slot)
                        .or_default()
                        .push(definition.clone());
                }
            }
        }
        Ok(())
    }

    fn sort_and_validate(&mut self) -> Result<(), ValdothEncounterError> {
        for dungeon_slot in 1..=25 {
            let packages = self.encounter_packages.get_mut(&dungeon_slot).ok_or(
                ValdothEncounterError::MissingCandidates {
                    subject: "encounter packages",
                    dungeon_slot,
                    floor_number: 1,
                    detail: "no non-deprecated package was loaded".to_owned(),
                },
            )?;
            packages.sort_by(|left, right| left.id.cmp(&right.id));
            if !packages
                .iter()
                .any(|package| package.supports(dungeon_slot, 1))
            {
                return Err(ValdothEncounterError::MissingCandidates {
                    subject: "floor-one encounter packages",
                    dungeon_slot,
                    floor_number: 1,
                    detail: "the loaded packages do not cover Floor 1".to_owned(),
                });
            }
        }
        self.enemy_archetypes
            .sort_by(|left, right| left.id().cmp(right.id()));
        for archetype in &self.enemy_archetypes {
            for behavior_ref in archetype.behavior_refs() {
                let behavior = self.enemy_behaviors.get(behavior_ref).ok_or_else(|| {
                    ValdothEncounterError::InvalidRecord {
                        id: archetype.id().to_owned(),
                        detail: format!("behavior reference {behavior_ref} was not loaded"),
                    }
                })?;
                if !archetype
                    .dungeon_slots()
                    .iter()
                    .any(|slot| behavior.supports(*slot, archetype.role()))
                {
                    return Err(ValdothEncounterError::InvalidRecord {
                        id: archetype.id().to_owned(),
                        detail: format!(
                            "behavior reference {behavior_ref} does not support the archetype role and dungeon slots"
                        ),
                    });
                }
            }
        }
        for dungeon_slot in 1..=25 {
            let profiles = self.difficulty_profiles.get_mut(&dungeon_slot).ok_or(
                ValdothEncounterError::MissingCandidates {
                    subject: "difficulty profiles",
                    dungeon_slot,
                    floor_number: 1,
                    detail: "no non-deprecated profile was loaded".to_owned(),
                },
            )?;
            profiles.sort_by(|left, right| left.id().cmp(right.id()));
            if !profiles
                .iter()
                .any(|profile| profile.supports(dungeon_slot, 1))
            {
                return Err(ValdothEncounterError::MissingCandidates {
                    subject: "Floor 1 difficulty profiles",
                    dungeon_slot,
                    floor_number: 1,
                    detail: "the loaded profiles do not cover epoch 1".to_owned(),
                });
            }
        }
        for (id, item) in &self.item_definitions {
            if id != item.id() {
                return Err(ValdothEncounterError::InvalidRecord {
                    id: id.clone(),
                    detail: "item definition map key diverged from stable ID".to_owned(),
                });
            }
        }
        Ok(())
    }
}

/// Failure while loading or deterministically composing an authored encounter.
#[derive(Debug)]
pub enum ValdothEncounterError {
    PackageManifest(ValdothContentError),
    Io {
        path: PathBuf,
        source: std::io::Error,
    },
    Json {
        path: PathBuf,
        line: usize,
        source: serde_json::Error,
    },
    DuplicateRecordId(String),
    UnexpectedRecordVersion {
        id: String,
        expected: &'static str,
        actual: String,
    },
    InvalidRecord {
        id: String,
        detail: String,
    },
    InvalidDungeonSlot(u8),
    MissingCandidates {
        subject: &'static str,
        dungeon_slot: u8,
        floor_number: u16,
        detail: String,
    },
    Stream(NamedStreamError),
    Random(DeterministicRngError),
}

impl fmt::Display for ValdothEncounterError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::PackageManifest(source) => {
                write!(
                    formatter,
                    "Valdoth package manifest validation failed: {source}"
                )
            }
            Self::Io { path, source } => write!(formatter, "could not read {path:?}: {source}"),
            Self::Json { path, line, source } => {
                write!(formatter, "invalid JSON in {path:?}:{line}: {source}")
            }
            Self::DuplicateRecordId(id) => write!(formatter, "duplicate Valdoth content ID: {id}"),
            Self::UnexpectedRecordVersion {
                id,
                expected,
                actual,
            } => write!(
                formatter,
                "Valdoth encounter record {id} uses {actual}, expected {expected}"
            ),
            Self::InvalidRecord { id, detail } => {
                write!(formatter, "invalid Valdoth authored record {id}: {detail}")
            }
            Self::InvalidDungeonSlot(slot) => {
                write!(formatter, "Valdoth dungeon slot {slot} is outside 1..=25")
            }
            Self::MissingCandidates {
                subject,
                dungeon_slot,
                floor_number,
                detail,
            } => write!(
                formatter,
                "no {subject} for dungeon {dungeon_slot:02} floor {floor_number}: {detail}"
            ),
            Self::Stream(source) => {
                write!(formatter, "could not derive encounter stream: {source}")
            }
            Self::Random(source) => {
                write!(formatter, "could not select encounter content: {source}")
            }
        }
    }
}

impl Error for ValdothEncounterError {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        match self {
            Self::PackageManifest(source) => Some(source),
            Self::Io { source, .. } => Some(source),
            Self::Json { source, .. } => Some(source),
            Self::Stream(source) => Some(source),
            Self::Random(source) => Some(source),
            _ => None,
        }
    }
}

impl From<NamedStreamError> for ValdothEncounterError {
    fn from(error: NamedStreamError) -> Self {
        Self::Stream(error)
    }
}

impl From<DeterministicRngError> for ValdothEncounterError {
    fn from(error: DeterministicRngError) -> Self {
        Self::Random(error)
    }
}

/// Composes one authored encounter plan with independent, named RNG streams.
#[derive(Default)]
pub struct ValdothDungeonEncounterPlanGenerator;

impl ValdothDungeonEncounterPlanGenerator {
    /// Generates a deterministic plan for the supplied dungeon/floor.
    pub fn generate(
        &self,
        catalog: &ValdothEncounterCatalog,
        master_seed: MasterSeed,
        dungeon_slot: u8,
        floor_number: u16,
    ) -> Result<GeneratedDungeonEncounterPlan, ValdothEncounterError> {
        if !(1..=25).contains(&dungeon_slot) {
            return Err(ValdothEncounterError::InvalidDungeonSlot(dungeon_slot));
        }
        let identity = [
            Text("valdoth"),
            Text("dungeon_encounter"),
            Number(u64::from(dungeon_slot)),
            Number(u64::from(floor_number)),
        ];
        let mut package_stream = derive_rng(
            master_seed,
            NamedStream::new(
                StreamDomain::Encounters,
                VALDOTH_DUNGEON_ENCOUNTER_PLAN_VERSION,
                &identity,
            ),
        )?;
        let mut enemy_stream = derive_rng(
            master_seed,
            NamedStream::new(
                StreamDomain::Enemies,
                VALDOTH_DUNGEON_ENCOUNTER_PLAN_VERSION,
                &identity,
            ),
        )?;
        let mut loot_stream = derive_rng(
            master_seed,
            NamedStream::new(
                StreamDomain::Loot,
                VALDOTH_DUNGEON_ENCOUNTER_PLAN_VERSION,
                &identity,
            ),
        )?;

        let packages = catalog.encounter_packages.get(&dungeon_slot).ok_or(
            ValdothEncounterError::MissingCandidates {
                subject: "encounter packages",
                dungeon_slot,
                floor_number,
                detail: "no package pool was loaded".to_owned(),
            },
        )?;
        let candidates = packages
            .iter()
            .filter(|package| {
                package.supports(dungeon_slot, floor_number)
                    && package.enemy_family_refs.iter().all(|family_ref| {
                        catalog.enemy_archetypes.iter().any(|archetype| {
                            archetype.supports(dungeon_slot, floor_number, family_ref)
                        })
                    })
            })
            .collect::<Vec<_>>();
        let package = select_weighted_reference(
            &mut package_stream,
            &candidates,
            "fully bindable encounter packages",
            dungeon_slot,
            floor_number,
            |package| package.weight_micros,
        )?;

        let mut selected_enemies = Vec::with_capacity(package.enemy_family_refs.len());
        let mut eligible_loot_ids = BTreeSet::new();
        for family_ref in &package.enemy_family_refs {
            let candidates = catalog
                .enemy_archetypes
                .iter()
                .filter(|archetype| archetype.supports(dungeon_slot, floor_number, family_ref))
                .collect::<Vec<_>>();
            let archetype = select_weighted_reference(
                &mut enemy_stream,
                &candidates,
                "enemy archetypes",
                dungeon_slot,
                floor_number,
                EnemyArchetypeDefinition::selection_weight_micros,
            )?;
            for item_id in archetype.loot_item_definition_refs() {
                if catalog
                    .item_definitions
                    .get(item_id)
                    .is_some_and(|item| item.supports(dungeon_slot, floor_number))
                {
                    eligible_loot_ids.insert(item_id.clone());
                }
            }
            selected_enemies.push(GeneratedEncounterEnemy {
                family_ref: family_ref.clone(),
                archetype_id: archetype.id().to_owned(),
                role: archetype.role().to_owned(),
                behavior_refs: archetype.behavior_refs().to_vec(),
                presentation_requirement_ids: archetype.presentation_requirement_ids().to_vec(),
            });
        }

        let hooked_loot_candidates = eligible_loot_ids
            .iter()
            .filter_map(|id| catalog.item_definitions.get(id))
            .collect::<Vec<_>>();
        let (loot_candidates, loot_source) = if hooked_loot_candidates.is_empty() {
            (
                catalog
                    .item_definitions
                    .values()
                    .filter(|item| item.supports(dungeon_slot, floor_number))
                    .collect::<Vec<_>>(),
                GeneratedEncounterLootSource::DungeonSlotDepthContext,
            )
        } else {
            (
                hooked_loot_candidates,
                GeneratedEncounterLootSource::EnemyArchetypeLootHook,
            )
        };
        let loot_definition = select_weighted_reference(
            &mut loot_stream,
            &loot_candidates,
            "loot definitions referenced by selected enemies",
            dungeon_slot,
            floor_number,
            ItemDefinition::selection_weight_micros,
        )?;

        Ok(GeneratedDungeonEncounterPlan {
            generator_version: VALDOTH_DUNGEON_ENCOUNTER_PLAN_VERSION.to_owned(),
            content_versions: vec![
                VALDOTH_ITEM_DEFINITIONS_CONTENT_VERSION.to_owned(),
                VALDOTH_TACTICAL_ECOLOGY_CONTENT_VERSION.to_owned(),
            ],
            dungeon_slot,
            floor_number,
            encounter_package_id: package.id.clone(),
            mechanic_refs: package.mechanic_refs.clone(),
            counterplay: package.counterplay.clone(),
            fairness_rules: package.fairness_rules.clone(),
            enemies: selected_enemies,
            loot: GeneratedEncounterLoot {
                source: loot_source,
                item_definition_id: loot_definition.id().to_owned(),
                category: loot_definition.category().to_owned(),
                display_name_seed: loot_definition.display_name_seed().to_owned(),
                rarity_ref: loot_definition.rarity_ref().to_owned(),
                presentation_requirement_ids: loot_definition
                    .presentation_requirement_ids()
                    .to_vec(),
            },
        })
    }
}

fn select_weighted_reference<'a, T>(
    stream: &mut Xoshiro256PlusPlus,
    candidates: &[&'a T],
    subject: &'static str,
    dungeon_slot: u8,
    floor_number: u16,
    weight_of: impl Fn(&T) -> u64,
) -> Result<&'a T, ValdothEncounterError> {
    if candidates.is_empty() {
        return Err(ValdothEncounterError::MissingCandidates {
            subject,
            dungeon_slot,
            floor_number,
            detail: "the eligible, canonically sorted pool was empty".to_owned(),
        });
    }
    let weights = candidates
        .iter()
        .map(|candidate| weight_of(candidate))
        .collect::<Vec<_>>();
    let index = stream
        .choose_weighted_index(&weights)
        .map_err(|error| match error {
            DeterministicRngError::EmptyWeight => ValdothEncounterError::MissingCandidates {
                subject,
                dungeon_slot,
                floor_number,
                detail: "the eligible, canonically sorted pool has no positive authored weight"
                    .to_owned(),
            },
            other => ValdothEncounterError::Random(other),
        })?;
    Ok(candidates[index])
}

fn validate_unique_id(
    loaded_ids: &mut BTreeSet<String>,
    id: &str,
) -> Result<(), ValdothEncounterError> {
    if loaded_ids.insert(id.to_owned()) {
        Ok(())
    } else {
        Err(ValdothEncounterError::DuplicateRecordId(id.to_owned()))
    }
}

fn validate_record_version(
    id: &str,
    actual: &str,
    expected: &'static str,
) -> Result<(), ValdothEncounterError> {
    if actual == expected {
        Ok(())
    } else {
        Err(ValdothEncounterError::UnexpectedRecordVersion {
            id: id.to_owned(),
            expected,
            actual: actual.to_owned(),
        })
    }
}

/// Converts an authored JSON decimal into exact fixed-point micro-weight
/// units. Selection never executes floating-point math, so content weights
/// replay identically across supported platforms.
fn parse_positive_weight(
    id: &str,
    value: &serde_json::Number,
) -> Result<u64, ValdothEncounterError> {
    let value = value.to_string();
    let (whole, fractional) = value.split_once('.').unwrap_or((&value, ""));
    let whole = whole
        .parse::<u64>()
        .map_err(|_| ValdothEncounterError::InvalidRecord {
            id: id.to_owned(),
            detail: format!("weight {value:?} is not a nonnegative decimal"),
        })?;
    if fractional.len() > 6 || !fractional.bytes().all(|byte| byte.is_ascii_digit()) {
        return Err(ValdothEncounterError::InvalidRecord {
            id: id.to_owned(),
            detail: format!("weight {value:?} must have no more than six decimal places"),
        });
    }
    let fractional = if fractional.is_empty() {
        0
    } else {
        fractional
            .parse::<u64>()
            .map_err(|_| ValdothEncounterError::InvalidRecord {
                id: id.to_owned(),
                detail: format!("weight {value:?} has an invalid fractional part"),
            })?
            .checked_mul(10_u64.pow((6 - fractional.len()) as u32))
            .ok_or_else(|| ValdothEncounterError::InvalidRecord {
                id: id.to_owned(),
                detail: format!("weight {value:?} overflows fixed-point precision"),
            })?
    };
    let scaled = whole
        .checked_mul(AUTHORED_WEIGHT_SCALE)
        .and_then(|whole| whole.checked_add(fractional))
        .ok_or_else(|| ValdothEncounterError::InvalidRecord {
            id: id.to_owned(),
            detail: format!("weight {value:?} exceeds fixed-point range"),
        })?;
    if scaled == 0 {
        return Err(ValdothEncounterError::InvalidRecord {
            id: id.to_owned(),
            detail: "weight must be greater than zero".to_owned(),
        });
    }
    Ok(scaled)
}

fn parse_dungeon_slots(id: &str, tags: &[String]) -> Result<Vec<u8>, ValdothEncounterError> {
    let mut slots = tags
        .iter()
        .filter_map(|tag| tag.strip_prefix("dungeon."))
        .filter_map(|suffix| suffix.parse::<u8>().ok())
        .filter(|slot| (1..=25).contains(slot))
        .collect::<Vec<_>>();
    slots.sort_unstable();
    slots.dedup();
    if slots.is_empty() {
        Err(ValdothEncounterError::InvalidRecord {
            id: id.to_owned(),
            detail: "missing a valid dungeon.01 through dungeon.25 tag".to_owned(),
        })
    } else {
        Ok(slots)
    }
}

fn parse_epoch_range(
    id: &str,
    variation_tags: &[String],
) -> Result<(u8, u8), ValdothEncounterError> {
    let epoch_min = variation_tags
        .iter()
        .find_map(|tag| tag.strip_prefix("epoch_min."))
        .and_then(|value| value.parse::<u8>().ok());
    let epoch_max = variation_tags
        .iter()
        .find_map(|tag| tag.strip_prefix("epoch_max."))
        .and_then(|value| value.parse::<u8>().ok());
    match (epoch_min, epoch_max) {
        (Some(minimum), Some(maximum))
            if (1..=12).contains(&minimum) && (1..=12).contains(&maximum) && minimum <= maximum =>
        {
            Ok((minimum, maximum))
        }
        _ => Err(ValdothEncounterError::InvalidRecord {
            id: id.to_owned(),
            detail: "requires ordered epoch_min.01 through epoch_max.12 variation tags".to_owned(),
        }),
    }
}

fn validate_encounter_package(
    package: &EncounterPackageDefinition,
) -> Result<(), ValdothEncounterError> {
    if package.floor_min > package.floor_max
        || package.enemy_family_refs.is_empty()
        || package.mechanic_refs.is_empty()
        || package.counterplay.trim().is_empty()
        || package.fairness_rules.is_empty()
    {
        return Err(ValdothEncounterError::InvalidRecord {
            id: package.id.clone(),
            detail: "requires an ordered floor range, families, mechanics, counterplay, and fairness rules".to_owned(),
        });
    }
    Ok(())
}

fn validate_enemy_archetype(
    archetype: &EnemyArchetypeDefinition,
) -> Result<(), ValdothEncounterError> {
    if !archetype.has_valid_floor_range()
        || archetype.family_refs().is_empty()
        || archetype.role().trim().is_empty()
        || archetype.behavior_refs().is_empty()
        || archetype.loot_item_definition_refs().is_empty()
        || archetype.presentation_requirement_ids().is_empty()
    {
        return Err(ValdothEncounterError::InvalidRecord {
            id: archetype.id().to_owned(),
            detail: "requires an ordered floor range, family, role, behavior, loot, and presentation references".to_owned(),
        });
    }
    Ok(())
}

fn validate_item_definition(item: &ItemDefinition) -> Result<(), ValdothEncounterError> {
    if !item.has_valid_floor_range()
        || item.category().trim().is_empty()
        || item.display_name_seed().trim().is_empty()
        || item.rarity_ref().trim().is_empty()
        || item.presentation_requirement_ids().is_empty()
    {
        return Err(ValdothEncounterError::InvalidRecord {
            id: item.id().to_owned(),
            detail: "requires an ordered floor range, category, display name, rarity, and presentation references".to_owned(),
        });
    }
    Ok(())
}

fn validate_enemy_behavior(
    behavior: &EnemyBehaviorDefinition,
) -> Result<(), ValdothEncounterError> {
    if behavior.has_required_fields() {
        Ok(())
    } else {
        Err(ValdothEncounterError::InvalidRecord {
            id: behavior.id().to_owned(),
            detail: "requires dungeon slots, compatible roles, readable behavior, telegraph, counterplay, positive difficulty cost, and epoch affinity 1..=12".to_owned(),
        })
    }
}

fn validate_difficulty_profile(
    profile: &EnemyDifficultyProfileDefinition,
) -> Result<(), ValdothEncounterError> {
    if profile.has_required_fields() {
        Ok(())
    } else {
        Err(ValdothEncounterError::InvalidRecord {
            id: profile.id().to_owned(),
            detail: "requires dungeon slots, ordered epoch range 1..=12, a positive budget and weight, pressure tags, and a design note".to_owned(),
        })
    }
}

#[derive(Deserialize)]
struct RawRecordHeader {
    record_type: String,
    #[serde(default)]
    component_kind: Option<String>,
}

#[derive(Deserialize)]
struct RawEncounterPackage {
    id: String,
    content_version: String,
    #[serde(default)]
    deprecated: bool,
    dungeon_slot: u8,
    floor_min: u16,
    floor_max: u16,
    enemy_family_refs: Vec<String>,
    mechanic_refs: Vec<String>,
    counterplay: String,
    fairness: Vec<String>,
    weight: serde_json::Number,
}

#[derive(Deserialize)]
struct RawEnemyArchetype {
    id: String,
    record_type: String,
    content_version: String,
    #[serde(default)]
    deprecated: bool,
    dungeon_tags: Vec<String>,
    tags: Vec<String>,
    floor_min: u16,
    floor_max: u16,
    role: String,
    behavior_refs: Vec<String>,
    loot_hook_refs: Vec<String>,
    presentation_requirements: Vec<String>,
    weight: serde_json::Number,
}

#[derive(Deserialize)]
struct RawEnemyBehavior {
    id: String,
    record_type: String,
    content_version: String,
    #[serde(default)]
    deprecated: bool,
    tags: Vec<String>,
    compatible_roles: Vec<String>,
    behavior_kind: String,
    telegraph: String,
    counterplay: String,
    difficulty_cost: serde_json::Number,
    epoch_affinity: u8,
}

#[derive(Deserialize)]
struct RawEnemyDifficultyProfile {
    id: String,
    record_type: String,
    content_version: String,
    #[serde(default)]
    deprecated: bool,
    tags: Vec<String>,
    variation_tags: Vec<String>,
    budget: serde_json::Number,
    pressure_tags: Vec<String>,
    design_note: String,
    weight: serde_json::Number,
}

#[derive(Deserialize)]
struct RawItemDefinition {
    id: String,
    record_type: String,
    content_version: String,
    #[serde(default)]
    deprecated: bool,
    tags: Vec<String>,
    depth_profile: RawDepthProfile,
    category: String,
    display_name_seed: String,
    rarity_ref: String,
    presentation_requirements: Vec<String>,
    weight: serde_json::Number,
}

#[derive(Deserialize)]
struct RawDepthProfile {
    floors: [u16; 2],
}

#[cfg(test)]
mod tests {
    use super::{
        VALDOTH_DUNGEON_ENCOUNTER_PLAN_VERSION, ValdothDungeonEncounterPlanGenerator,
        ValdothEncounterCatalog,
    };
    use crate::generation::master_seed::MasterSeed;

    #[test]
    fn first_floor_plan_is_reproducible_and_binds_authored_enemy_loot() {
        let catalog = ValdothEncounterCatalog::load_development().expect("catalog loads");
        let seed = MasterSeed::from_bytes([0x21; 32]);
        let first = ValdothDungeonEncounterPlanGenerator
            .generate(&catalog, seed, 1, 1)
            .expect("first plan generates");
        let second = ValdothDungeonEncounterPlanGenerator
            .generate(&catalog, seed, 1, 1)
            .expect("same plan generates");

        assert_eq!(first, second);
        assert_eq!(
            first.generator_version(),
            VALDOTH_DUNGEON_ENCOUNTER_PLAN_VERSION
        );
        assert!(!first.enemies().is_empty());
        assert!(
            first
                .enemies()
                .iter()
                .all(|enemy| !enemy.behavior_refs().is_empty())
        );
        assert!(!first.loot().item_definition_id().is_empty());
    }
}
