//! Stable presentation-only identities for the first processed Valdoth art.
//!
//! These values are not gameplay/content IDs, atlas coordinates, SDL handles,
//! or save data.  They name a deliberately small processed bundle so pure
//! presentation can request a frame while a platform adapter owns loading and
//! texture lifetime.  Repacking or replacing the underlying files must retain
//! these identities or explicitly migrate the presentation contract.

/// A stable frame inside the first Kenney-derived runtime bundle.
///
/// The enum is intentionally small.  It proves the source-to-runtime path for
/// floor, wall, player, and marker visuals; it does not declare a final art
/// direction, an animation system, an autotiler, or an actor appearance model.
#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub enum RuntimeArtFrame {
    OverworldGrass,
    DungeonFloor,
    DungeonWall,
    PlayerAdventurer,
    EncounterMarker,
}

impl RuntimeArtFrame {
    /// Every frame required by the bounded starter bundle.  The SDL adapter
    /// loads this closed set once at host startup, never per draw call.
    pub const ALL: [Self; 5] = [
        Self::OverworldGrass,
        Self::DungeonFloor,
        Self::DungeonWall,
        Self::PlayerAdventurer,
        Self::EncounterMarker,
    ];

    /// Namespaced stable identity recorded in `assets/asset_manifest.json`.
    #[must_use]
    pub const fn stable_id(self) -> &'static str {
        match self {
            Self::OverworldGrass => "asset.valdoth.frame.overworld.grass.kenney_base.v1",
            Self::DungeonFloor => "asset.valdoth.frame.dungeon.floor.kenney_dungeon.v1",
            Self::DungeonWall => "asset.valdoth.frame.dungeon.wall.kenney_dungeon.v1",
            Self::PlayerAdventurer => "asset.valdoth.frame.player.adventurer.kenney_characters.v1",
            Self::EncounterMarker => "asset.valdoth.frame.encounter.marker.kenney_characters.v1",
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
