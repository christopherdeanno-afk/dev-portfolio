//! Shared deterministic core for both executable entry points.
//!
//! The package currently exposes bounded lifecycle/runtime, deterministic,
//! save, platform, renderer-neutral presentation, local gameplay foundations,
//! and bounded Valdoth world/encounter-plan generation. It does not yet expose
//! content-spawned actors, item instances, networking, or release systems.

pub mod app;
pub mod enemies;
pub mod game;
pub mod generation;
pub mod input;
pub mod items;
pub mod platform;
pub mod rendering;
pub mod replay;
pub mod runtime;
pub mod save;
pub mod world;
