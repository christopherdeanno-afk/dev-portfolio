//! Stable semantic actions consumed above the physical-device boundary.

/// A device-independent action identity. These identifiers deliberately do not
/// contain SDL scancodes, controller button numbers, or user binding details.
#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub enum SemanticAction {
    MoveUp,
    MoveDown,
    MoveLeft,
    MoveRight,
    Attack,
    UseItem,
    Confirm,
    Cancel,
    Pause,
}

/// A compact, device-free held-action snapshot consumed at an explicit
/// simulation tick boundary. It is derived from `SemanticInput`; gameplay
/// cannot see raw device identifiers or host event timing through this type.
#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub struct ActionState {
    held_bits: u16,
    pressed_bits: u16,
}

impl ActionState {
    #[must_use]
    pub fn from_held<I>(actions: I) -> Self
    where
        I: IntoIterator<Item = SemanticAction>,
    {
        let mut state = Self::default();
        for action in actions {
            state.held_bits |= action_bit(action);
        }
        state
    }

    #[must_use]
    pub fn from_pressed<I>(actions: I) -> Self
    where
        I: IntoIterator<Item = SemanticAction>,
    {
        let mut state = Self::default();
        for action in actions {
            state.pressed_bits |= action_bit(action);
        }
        state
    }

    #[must_use]
    pub fn from_held_and_pressed<I, J>(held_actions: I, pressed_actions: J) -> Self
    where
        I: IntoIterator<Item = SemanticAction>,
        J: IntoIterator<Item = SemanticAction>,
    {
        let mut state = Self::from_held(held_actions);
        for action in pressed_actions {
            state.pressed_bits |= action_bit(action);
        }
        state
    }

    #[must_use]
    pub const fn is_held(self, action: SemanticAction) -> bool {
        self.held_bits & action_bit(action) != 0
    }

    #[must_use]
    pub const fn was_pressed(self, action: SemanticAction) -> bool {
        self.pressed_bits & action_bit(action) != 0
    }
}

const fn action_bit(action: SemanticAction) -> u16 {
    match action {
        SemanticAction::MoveUp => 1 << 0,
        SemanticAction::MoveDown => 1 << 1,
        SemanticAction::MoveLeft => 1 << 2,
        SemanticAction::MoveRight => 1 << 3,
        SemanticAction::Attack => 1 << 4,
        SemanticAction::UseItem => 1 << 5,
        SemanticAction::Confirm => 1 << 6,
        SemanticAction::Cancel => 1 << 7,
        SemanticAction::Pause => 1 << 8,
    }
}

/// A semantic action transition in normalized host-arrival order.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum ActionEdge {
    Pressed(SemanticAction),
    Released(SemanticAction),
}

impl ActionEdge {
    #[must_use]
    pub const fn action(self) -> SemanticAction {
        match self {
            Self::Pressed(action) | Self::Released(action) => action,
        }
    }
}
