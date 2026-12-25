//! Stable presentation-only identities for the processed Valdoth art bundles.
//!
//! These values are not gameplay/content IDs, atlas coordinates, SDL handles,
//! or save data. They name the retained Kenney starter frames and the
//! presentation-only generated dungeon demo frames so pure presentation can
//! request a frame while a platform adapter owns loading and texture lifetime.
//! Repacking or replacing the underlying files must retain these identities or
//! explicitly migrate the presentation contract.

/// A stable frame inside the first Kenney-derived runtime bundle.
///
/// This is a closed presentation vocabulary for the retained Kenney starter,
/// generated demo, and reference-backed dungeon bundles. It does not declare a
/// final art direction, an animation system, an autotiler, or an actor
/// appearance model.
#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub enum RuntimeArtFrame {
    OverworldGrass,
    DungeonFloor,
    DungeonWall,
    PlayerAdventurer,
    EncounterMarker,
    GeneratedDungeonFloor,
    GeneratedDungeonWall,
    GeneratedPlayer,
    GeneratedEncounter,
    GeneratedChest,
    GeneratedDescent,
    GeneratedTorch,
    GeneratedWallTorch,
    GeneratedBones,
    GeneratedCrackedFloor,
    GeneratedFloorMoss,
    GeneratedPillar,
    GeneratedDoor,
    ReferenceDungeonFloorA,
    ReferenceDungeonFloorB,
    ReferenceDungeonFloorC,
    ReferenceDungeonFloorD,
    ReferenceDungeonFloorE,
    ReferenceDungeonWallA,
    ReferenceDungeonWallB,
    ReferenceDungeonWallC,
    ReferencePlayerFront,
    ReferencePlayerBack,
    ReferencePlayerSide,
    ReferencePlayerAttack,
    ReferenceEnemyFront,
    ReferenceEnemyBack,
    ReferenceEnemySide,
    ReferenceEnemyAttack,
    ReferenceChest,
    ReferenceDescent,
    ReferenceDoor,
    ReferenceTorch,
    ReferenceWallTorch,
    ReferenceBones,
    ReferenceCrackedFloor,
    ReferenceFloorMoss,
    ReferencePillar,
}

impl RuntimeArtFrame {
    /// Every frame required by the retained runtime bundles. The SDL adapter
    /// loads this closed set once at host startup, never per draw call.
    pub const ALL: [Self; 43] = [
        Self::OverworldGrass,
        Self::DungeonFloor,
        Self::DungeonWall,
        Self::PlayerAdventurer,
        Self::EncounterMarker,
        Self::GeneratedDungeonFloor,
        Self::GeneratedDungeonWall,
        Self::GeneratedPlayer,
        Self::GeneratedEncounter,
        Self::GeneratedChest,
        Self::GeneratedDescent,
        Self::GeneratedTorch,
        Self::GeneratedWallTorch,
        Self::GeneratedBones,
        Self::GeneratedCrackedFloor,
        Self::GeneratedFloorMoss,
        Self::GeneratedPillar,
        Self::GeneratedDoor,
        Self::ReferenceDungeonFloorA,
        Self::ReferenceDungeonFloorB,
        Self::ReferenceDungeonFloorC,
        Self::ReferenceDungeonFloorD,
        Self::ReferenceDungeonFloorE,
        Self::ReferenceDungeonWallA,
        Self::ReferenceDungeonWallB,
        Self::ReferenceDungeonWallC,
        Self::ReferencePlayerFront,
        Self::ReferencePlayerBack,
        Self::ReferencePlayerSide,
        Self::ReferencePlayerAttack,
        Self::ReferenceEnemyFront,
        Self::ReferenceEnemyBack,
        Self::ReferenceEnemySide,
        Self::ReferenceEnemyAttack,
        Self::ReferenceChest,
        Self::ReferenceDescent,
        Self::ReferenceDoor,
        Self::ReferenceTorch,
        Self::ReferenceWallTorch,
        Self::ReferenceBones,
        Self::ReferenceCrackedFloor,
        Self::ReferenceFloorMoss,
        Self::ReferencePillar,
    ];

    /// Namespaced stable identity recorded in the relevant source/bundle
    /// provenance manifest (Kenney frames use `assets/asset_manifest.json`; the
    /// generated demo set is documented in the local generated-art record).
    #[must_use]
    pub const fn stable_id(self) -> &'static str {
        match self {
            Self::OverworldGrass => "asset.valdoth.frame.overworld.grass.kenney_base.v1",
            Self::DungeonFloor => "asset.valdoth.frame.dungeon.floor.kenney_dungeon.v1",
            Self::DungeonWall => "asset.valdoth.frame.dungeon.wall.kenney_dungeon.v1",
            Self::PlayerAdventurer => "asset.valdoth.frame.player.adventurer.kenney_characters.v1",
            Self::EncounterMarker => "asset.valdoth.frame.encounter.marker.kenney_characters.v1",
            Self::GeneratedDungeonFloor => "asset.valdoth.frame.dungeon.floor.generated_demo.v1",
            Self::GeneratedDungeonWall => "asset.valdoth.frame.dungeon.wall.generated_demo.v1",
            Self::GeneratedPlayer => "asset.valdoth.frame.player.generated_demo.v1",
            Self::GeneratedEncounter => "asset.valdoth.frame.encounter.generated_demo.v1",
            Self::GeneratedChest => "asset.valdoth.frame.chest.generated_demo.v1",
            Self::GeneratedDescent => "asset.valdoth.frame.descent.generated_demo.v1",
            Self::GeneratedTorch => "asset.valdoth.frame.torch.generated_demo.v1",
            Self::GeneratedWallTorch => "asset.valdoth.frame.wall_torch.generated_demo.v1",
            Self::GeneratedBones => "asset.valdoth.frame.bones.generated_demo.v1",
            Self::GeneratedCrackedFloor => "asset.valdoth.frame.cracked_floor.generated_demo.v1",
            Self::GeneratedFloorMoss => "asset.valdoth.frame.floor_moss.generated_demo.v1",
            Self::GeneratedPillar => "asset.valdoth.frame.pillar.generated_demo.v1",
            Self::GeneratedDoor => "asset.valdoth.frame.door.generated_demo.v1",
            Self::ReferenceDungeonFloorA => "asset.valdoth.frame.dungeon.floor.reference_a.v1",
            Self::ReferenceDungeonFloorB => "asset.valdoth.frame.dungeon.floor.reference_b.v1",
            Self::ReferenceDungeonFloorC => "asset.valdoth.frame.dungeon.floor.reference_c.v1",
            Self::ReferenceDungeonFloorD => "asset.valdoth.frame.dungeon.floor.reference_d.v1",
            Self::ReferenceDungeonFloorE => "asset.valdoth.frame.dungeon.floor.reference_e.v1",
            Self::ReferenceDungeonWallA => "asset.valdoth.frame.dungeon.wall.reference_a.v1",
            Self::ReferenceDungeonWallB => "asset.valdoth.frame.dungeon.wall.reference_b.v1",
            Self::ReferenceDungeonWallC => "asset.valdoth.frame.dungeon.wall.reference_c.v1",
            Self::ReferencePlayerFront => "asset.valdoth.frame.player.reference.front.v1",
            Self::ReferencePlayerBack => "asset.valdoth.frame.player.reference.back.v1",
            Self::ReferencePlayerSide => "asset.valdoth.frame.player.reference.side.v1",
            Self::ReferencePlayerAttack => "asset.valdoth.frame.player.reference.attack.v1",
            Self::ReferenceEnemyFront => "asset.valdoth.frame.enemy.reference.front.v1",
            Self::ReferenceEnemyBack => "asset.valdoth.frame.enemy.reference.back.v1",
            Self::ReferenceEnemySide => "asset.valdoth.frame.enemy.reference.side.v1",
            Self::ReferenceEnemyAttack => "asset.valdoth.frame.enemy.reference.attack.v1",
            Self::ReferenceChest => "asset.valdoth.frame.chest.reference.v1",
            Self::ReferenceDescent => "asset.valdoth.frame.descent.reference.v1",
            Self::ReferenceDoor => "asset.valdoth.frame.door.reference.v1",
            Self::ReferenceTorch => "asset.valdoth.frame.torch.reference.v1",
            Self::ReferenceWallTorch => "asset.valdoth.frame.wall_torch.reference.v1",
            Self::ReferenceBones => "asset.valdoth.frame.bones.reference.v1",
            Self::ReferenceCrackedFloor => "asset.valdoth.frame.cracked_floor.reference.v1",
            Self::ReferenceFloorMoss => "asset.valdoth.frame.floor_moss.reference.v1",
            Self::ReferencePillar => "asset.valdoth.frame.pillar.reference.v1",
        }
    }

    /// Repository-relative path that becomes executable-relative in a staged
    /// player package.  The files are SDL-native BMPs so the shipped game does
    /// not require SDL_image or a system PNG decoder.
    #[must_use]
    pub const fn bundle_relative_path(self) -> &'static str {
        match self {
            Self::OverworldGrass => {
                "assets/processed/tilesets/valdoth_kenney_overworld_grass_v1.bmp"
            }
            Self::DungeonFloor => "assets/processed/tilesets/valdoth_kenney_dungeon_floor_v1.bmp",
            Self::DungeonWall => "assets/processed/tilesets/valdoth_kenney_dungeon_wall_v1.bmp",
            Self::PlayerAdventurer => {
                "assets/processed/sprite_atlases/valdoth_kenney_player_adventurer_v1.bmp"
            }
            Self::EncounterMarker => {
                "assets/processed/sprite_atlases/valdoth_kenney_encounter_marker_v1.bmp"
            }
            Self::GeneratedDungeonFloor => {
                "assets/processed/sprite_atlases/valdoth_generated_floor_v1.bmp"
            }
            Self::GeneratedDungeonWall => {
                "assets/processed/sprite_atlases/valdoth_generated_wall_v1.bmp"
            }
            Self::GeneratedPlayer => {
                "assets/processed/sprite_atlases/valdoth_generated_player_v1.bmp"
            }
            Self::GeneratedEncounter => {
                "assets/processed/sprite_atlases/valdoth_generated_enemy_v1.bmp"
            }
            Self::GeneratedChest => {
                "assets/processed/sprite_atlases/valdoth_generated_chest_v1.bmp"
            }
            Self::GeneratedDescent => {
                "assets/processed/sprite_atlases/valdoth_generated_descent_v1.bmp"
            }
            Self::GeneratedTorch => {
                "assets/processed/sprite_atlases/valdoth_generated_torch_v1.bmp"
            }
            Self::GeneratedWallTorch => {
                "assets/processed/sprite_atlases/valdoth_generated_wall_torch_v1.bmp"
            }
            Self::GeneratedBones => {
                "assets/processed/sprite_atlases/valdoth_generated_bones_v1.bmp"
            }
            Self::GeneratedCrackedFloor => {
                "assets/processed/sprite_atlases/valdoth_generated_cracked_v1.bmp"
            }
            Self::GeneratedFloorMoss => {
                "assets/processed/sprite_atlases/valdoth_generated_floor_moss_v1.bmp"
            }
            Self::GeneratedPillar => {
                "assets/processed/sprite_atlases/valdoth_generated_pillar_v1.bmp"
            }
            Self::GeneratedDoor => "assets/processed/sprite_atlases/valdoth_generated_door_v1.bmp",
            Self::ReferenceDungeonFloorA => {
                "assets/processed/sprite_atlases/valdoth_reference_floor_1_v1.bmp"
            }
            Self::ReferenceDungeonFloorB => {
                "assets/processed/sprite_atlases/valdoth_reference_floor_2_v1.bmp"
            }
            Self::ReferenceDungeonFloorC => {
                "assets/processed/sprite_atlases/valdoth_reference_floor_3_v1.bmp"
            }
            Self::ReferenceDungeonFloorD => {
                "assets/processed/sprite_atlases/valdoth_reference_floor_4_v1.bmp"
            }
            Self::ReferenceDungeonFloorE => {
                "assets/processed/sprite_atlases/valdoth_reference_floor_5_v1.bmp"
            }
            Self::ReferenceDungeonWallA => {
                "assets/processed/sprite_atlases/valdoth_reference_wall_1_v1.bmp"
            }
            Self::ReferenceDungeonWallB => {
                "assets/processed/sprite_atlases/valdoth_reference_wall_2_v1.bmp"
            }
            Self::ReferenceDungeonWallC => {
                "assets/processed/sprite_atlases/valdoth_reference_wall_3_v1.bmp"
            }
            Self::ReferencePlayerFront => {
                "assets/processed/sprite_atlases/valdoth_reference_player_front_v1.bmp"
            }
            Self::ReferencePlayerBack => {
                "assets/processed/sprite_atlases/valdoth_reference_player_back_v1.bmp"
            }
            Self::ReferencePlayerSide => {
                "assets/processed/sprite_atlases/valdoth_reference_player_side_v1.bmp"
            }
            Self::ReferencePlayerAttack => {
                "assets/processed/sprite_atlases/valdoth_reference_player_attack_v1.bmp"
            }
            Self::ReferenceEnemyFront => {
                "assets/processed/sprite_atlases/valdoth_reference_enemy_front_v1.bmp"
            }
            Self::ReferenceEnemyBack => {
                "assets/processed/sprite_atlases/valdoth_reference_enemy_back_v1.bmp"
            }
            Self::ReferenceEnemySide => {
                "assets/processed/sprite_atlases/valdoth_reference_enemy_side_v1.bmp"
            }
            Self::ReferenceEnemyAttack => {
                "assets/processed/sprite_atlases/valdoth_reference_enemy_attack_v1.bmp"
            }
            Self::ReferenceChest => {
                "assets/processed/sprite_atlases/valdoth_reference_chest_v1.bmp"
            }
            Self::ReferenceDescent => {
                "assets/processed/sprite_atlases/valdoth_reference_descent_v1.bmp"
            }
            Self::ReferenceDoor => "assets/processed/sprite_atlases/valdoth_reference_door_v1.bmp",
            Self::ReferenceTorch => {
                "assets/processed/sprite_atlases/valdoth_reference_torch_v1.bmp"
            }
            Self::ReferenceWallTorch => {
                "assets/processed/sprite_atlases/valdoth_reference_wall_torch_v1.bmp"
            }
            Self::ReferenceBones => {
                "assets/processed/sprite_atlases/valdoth_reference_bones_v1.bmp"
            }
            Self::ReferenceCrackedFloor => {
                "assets/processed/sprite_atlases/valdoth_reference_floor_3_v1.bmp"
            }
            Self::ReferenceFloorMoss => {
                "assets/processed/sprite_atlases/valdoth_reference_floor_4_v1.bmp"
            }
            Self::ReferencePillar => {
                "assets/processed/sprite_atlases/valdoth_reference_pillar_v1.bmp"
            }
        }
    }

    #[must_use]
    pub const fn logical_width_pixels(self) -> u32 {
        16
    }

    #[must_use]
    pub const fn logical_height_pixels(self) -> u32 {
        16
    }
}
