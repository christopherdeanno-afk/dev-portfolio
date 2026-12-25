//! Player-facing save/load menu state and overlay.
//!
//! This module is pure and SDL-free. It tracks a three-slot save menu, processes
//! semantic input, and produces a renderer-neutral overlay. The actual repository
//! I/O is wired by the graphical host loop above this layer.

use crate::{
    input::SemanticAction,
    rendering::{
        LOGICAL_VIEWPORT_HEIGHT, LOGICAL_VIEWPORT_WIDTH, LogicalRect, PresentationFrameBuilder,
        RenderLayer, Rgba,
    },
};

const SLOT_COUNT: usize = 3;
const PANEL_X: i32 = 80;
const PANEL_Y: i32 = 40;
const PANEL_WIDTH: u32 = 160;
const PANEL_HEIGHT: u32 = 100;
const SLOT_WIDTH: u32 = 120;
const SLOT_HEIGHT: u32 = 18;
const SLOT_GAP: u32 = 6;
const SLOT_START_Y: i32 = 60;

/// Whether the selected slot will be saved to or loaded from.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum SaveMenuMode {
    Save,
    Load,
}

/// Pure save-menu state machine. Holds UI state and pending I/O requests for
/// the host loop to execute.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct SaveMenu {
    open: bool,
    selected_slot: usize,
    mode: SaveMenuMode,
    slot_occupied: [bool; SLOT_COUNT],
    pending_save: Option<usize>,
    pending_load: Option<usize>,
}

impl SaveMenu {
    /// Creates a closed save menu for the fixed three-slot layout.
    #[must_use]
    pub fn new() -> Self {
        Self {
            open: false,
            selected_slot: 0,
            mode: SaveMenuMode::Save,
            slot_occupied: [false; SLOT_COUNT],
            pending_save: None,
            pending_load: None,
        }
    }

    /// Opens the menu. Preserves the current mode and selection.
    pub fn open(&mut self) {
        self.open = true;
    }

    /// Closes the menu and drops any pending requests.
    pub fn close(&mut self) {
        self.open = false;
        self.pending_save = None;
        self.pending_load = None;
    }

    /// Toggles the menu open or closed.
    pub fn toggle(&mut self) {
        if self.open {
            self.close();
        } else {
            self.open();
        }
    }

    #[must_use]
    pub fn is_open(&self) -> bool {
        self.open
    }

    #[must_use]
    pub fn selected_slot(&self) -> usize {
        self.selected_slot
    }

    #[must_use]
    pub fn mode(&self) -> SaveMenuMode {
        self.mode
    }

    #[must_use]
    pub fn slot_count(&self) -> usize {
        SLOT_COUNT
    }

    #[must_use]
    pub fn is_slot_occupied(&self, slot: usize) -> bool {
        self.slot_occupied.get(slot).copied().unwrap_or(false)
    }

    /// Marks whether a slot contains a save. The host loop updates this when the
    /// menu opens or after a save completes.
    pub fn set_slot_occupied(&mut self, slot: usize, occupied: bool) {
        if let Some(entry) = self.slot_occupied.get_mut(slot) {
            *entry = occupied;
        }
    }

    /// Processes a single press-edge action while the menu is open.
    pub fn handle_action_edge(&mut self, action: SemanticAction) {
        if !self.open {
            if action == SemanticAction::Pause {
                self.open();
            }
            return;
        }

        match action {
            SemanticAction::Pause | SemanticAction::Cancel => self.close(),
            SemanticAction::MoveUp => {
                self.selected_slot = self.selected_slot.checked_sub(1).unwrap_or(SLOT_COUNT - 1);
            }
            SemanticAction::MoveDown => {
                self.selected_slot = (self.selected_slot + 1) % SLOT_COUNT;
            }
            SemanticAction::MoveLeft | SemanticAction::MoveRight => {
                self.mode = match self.mode {
                    SaveMenuMode::Save => SaveMenuMode::Load,
                    SaveMenuMode::Load => SaveMenuMode::Save,
                };
            }
            SemanticAction::Confirm => match self.mode {
                SaveMenuMode::Save => self.pending_save = Some(self.selected_slot),
                SaveMenuMode::Load => {
                    if self.is_slot_occupied(self.selected_slot) {
                        self.pending_load = Some(self.selected_slot);
                    }
                }
            },
            SemanticAction::Attack | SemanticAction::UseItem => {}
        }
    }

    /// Takes a pending save request, if any, so the host can execute it.
    pub fn take_save_request(&mut self) -> Option<usize> {
        self.pending_save.take()
    }

    /// Takes a pending load request, if any, so the host can execute it.
    pub fn take_load_request(&mut self) -> Option<usize> {
        self.pending_load.take()
    }
}

impl Default for SaveMenu {
    fn default() -> Self {
        Self::new()
    }
}

/// Draws the save menu overlay on top of an existing frame builder. The caller
/// must use a screen-space camera (0,0 at viewport top-left) so UI rectangles
/// map directly to the logical viewport.
pub fn add_save_menu_overlay(builder: &mut PresentationFrameBuilder, menu: &SaveMenu) {
    if !menu.is_open() {
        return;
    }

    const BACKDROP: Rgba = Rgba::opaque(9, 12, 19);
    const PANEL: Rgba = Rgba::opaque(29, 38, 48);
    const PANEL_TRIM: Rgba = Rgba::opaque(120, 130, 140);
    const SLOT_EMPTY: Rgba = Rgba::opaque(46, 56, 64);
    const SLOT_OCCUPIED: Rgba = Rgba::opaque(69, 101, 75);
    const SLOT_SELECTED_TRIM: Rgba = Rgba::opaque(255, 255, 255);
    const MODE_SAVE: Rgba = Rgba::opaque(100, 200, 110);
    const MODE_LOAD: Rgba = Rgba::opaque(100, 160, 210);

    // Darken the playfield behind the menu.
    builder.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(
            0,
            0,
            LOGICAL_VIEWPORT_WIDTH as u32,
            LOGICAL_VIEWPORT_HEIGHT as u32,
        ),
        Rgba {
            red: BACKDROP.red,
            green: BACKDROP.green,
            blue: BACKDROP.blue,
            alpha: 180,
        },
    );

    // Centered menu panel.
    builder.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(PANEL_X, PANEL_Y, PANEL_WIDTH, PANEL_HEIGHT),
        PANEL_TRIM,
    );
    builder.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(PANEL_X + 2, PANEL_Y + 2, PANEL_WIDTH - 4, PANEL_HEIGHT - 4),
        PANEL,
    );

    // Mode header bar across the top of the panel. Save is green, Load is blue.
    let mode_color = match menu.mode() {
        SaveMenuMode::Save => MODE_SAVE,
        SaveMenuMode::Load => MODE_LOAD,
    };
    builder.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(PANEL_X + 2, PANEL_Y + 2, PANEL_WIDTH - 4, 8),
        mode_color,
    );

    for slot in 0..SLOT_COUNT {
        let slot_y = SLOT_START_Y + (slot as i32) * (SLOT_HEIGHT as i32 + SLOT_GAP as i32);
        let slot_x = (LOGICAL_VIEWPORT_WIDTH - SLOT_WIDTH as i32) / 2;

        let slot_color = if menu.is_slot_occupied(slot) {
            SLOT_OCCUPIED
        } else {
            SLOT_EMPTY
        };

        if slot == menu.selected_slot() {
            // Selected slot gets a full bright fill plus a white border.
            builder.add_screen_rect(
                RenderLayer::Ui,
                LogicalRect::new(slot_x, slot_y, SLOT_WIDTH, SLOT_HEIGHT),
                SLOT_SELECTED_TRIM,
            );
            builder.add_screen_rect(
                RenderLayer::Ui,
                LogicalRect::new(slot_x + 2, slot_y + 2, SLOT_WIDTH - 4, SLOT_HEIGHT - 4),
                slot_color,
            );
        } else {
            builder.add_screen_rect(
                RenderLayer::Ui,
                LogicalRect::new(slot_x, slot_y, SLOT_WIDTH, SLOT_HEIGHT),
                slot_color,
            );
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn menu_starts_closed() {
        let menu = SaveMenu::new();
        assert!(!menu.is_open());
        assert_eq!(menu.selected_slot(), 0);
        assert_eq!(menu.mode(), SaveMenuMode::Save);
    }

    #[test]
    fn pause_toggles_menu() {
        let mut menu = SaveMenu::new();
        menu.handle_action_edge(SemanticAction::Pause);
        assert!(menu.is_open());
        menu.handle_action_edge(SemanticAction::Pause);
        assert!(!menu.is_open());
    }

    #[test]
    fn cancel_closes_menu() {
        let mut menu = SaveMenu::new();
        menu.open();
        menu.handle_action_edge(SemanticAction::Cancel);
        assert!(!menu.is_open());
    }

    #[test]
    fn close_clears_pending_requests() {
        let mut menu = SaveMenu::new();
        menu.open();
        menu.handle_action_edge(SemanticAction::Confirm);
        assert_eq!(menu.take_save_request(), Some(0));

        menu.handle_action_edge(SemanticAction::MoveDown);
        menu.handle_action_edge(SemanticAction::Confirm);
        menu.close();
        assert!(!menu.is_open());
        assert_eq!(menu.take_save_request(), None);
        assert_eq!(menu.take_load_request(), None);
    }

    #[test]
    fn navigation_wraps_within_slots() {
        let mut menu = SaveMenu::new();
        menu.open();
        menu.handle_action_edge(SemanticAction::MoveDown);
        menu.handle_action_edge(SemanticAction::MoveDown);
        assert_eq!(menu.selected_slot(), 2);
        menu.handle_action_edge(SemanticAction::MoveDown);
        assert_eq!(menu.selected_slot(), 0);
        menu.handle_action_edge(SemanticAction::MoveUp);
        assert_eq!(menu.selected_slot(), 2);
    }

    #[test]
    fn left_and_right_switch_mode() {
        let mut menu = SaveMenu::new();
        menu.open();
        menu.handle_action_edge(SemanticAction::MoveRight);
        assert_eq!(menu.mode(), SaveMenuMode::Load);
        menu.handle_action_edge(SemanticAction::MoveLeft);
        assert_eq!(menu.mode(), SaveMenuMode::Save);
    }

    #[test]
    fn save_request_is_queued_on_confirm() {
        let mut menu = SaveMenu::new();
        menu.open();
        menu.handle_action_edge(SemanticAction::MoveDown);
        menu.handle_action_edge(SemanticAction::Confirm);
        assert_eq!(menu.take_save_request(), Some(1));
    }

    #[test]
    fn load_request_only_queued_when_slot_occupied() {
        let mut menu = SaveMenu::new();
        menu.open();
        menu.set_mode(SaveMenuMode::Load);
        menu.handle_action_edge(SemanticAction::Confirm);
        assert_eq!(menu.take_load_request(), None);

        menu.set_slot_occupied(0, true);
        menu.handle_action_edge(SemanticAction::Confirm);
        assert_eq!(menu.take_load_request(), Some(0));
    }

    #[test]
    fn overlay_adds_ui_commands_when_open() {
        use crate::rendering::{Camera, DrawCommand, PresentationFrameBuilder};

        let mut builder = PresentationFrameBuilder::new(Camera::new(
            0,
            0,
            LOGICAL_VIEWPORT_WIDTH as u32,
            LOGICAL_VIEWPORT_HEIGHT as u32,
        ));

        let closed_menu = SaveMenu::new();
        add_save_menu_overlay(&mut builder, &closed_menu);
        let closed_frame = builder
            .clone()
            .finish(crate::rendering::Rgba::opaque(0, 0, 0));
        let closed_ui_count = closed_frame
            .commands()
            .iter()
            .filter(|command| {
                matches!(
                    command,
                    DrawCommand::FillRect {
                        layer: RenderLayer::Ui,
                        ..
                    }
                )
            })
            .count();
        assert_eq!(closed_ui_count, 0);

        let mut open_menu = SaveMenu::new();
        open_menu.open();
        builder = PresentationFrameBuilder::new(Camera::new(
            0,
            0,
            LOGICAL_VIEWPORT_WIDTH as u32,
            LOGICAL_VIEWPORT_HEIGHT as u32,
        ));
        add_save_menu_overlay(&mut builder, &open_menu);
        let open_frame = builder.finish(crate::rendering::Rgba::opaque(0, 0, 0));
        let open_ui_count = open_frame
            .commands()
            .iter()
            .filter(|command| {
                matches!(
                    command,
                    DrawCommand::FillRect {
                        layer: RenderLayer::Ui,
                        ..
                    }
                )
            })
            .count();
        assert!(open_ui_count > 0);
    }

    impl SaveMenu {
        fn set_mode(&mut self, mode: SaveMenuMode) {
            self.mode = mode;
        }
    }
}
