//! Pure mapping from normalized device controls to stable semantic actions.

use std::collections::BTreeSet;

use crate::{
    input::actions::{ActionEdge, ActionState, SemanticAction},
    platform::input_backend::{AxisDirection, DeviceControl, DeviceInputEvent},
};

/// The temporary local profile digitizes the left stick with a stable
/// hysteresis band. Values at or beyond the enter threshold begin movement;
/// they must return inside the smaller exit threshold before movement releases.
/// This is an input-layer policy, never authoritative simulation state.
pub const CONTROLLER_AXIS_ENTER_THRESHOLD: i16 = 12_000;
pub const CONTROLLER_AXIS_EXIT_THRESHOLD: i16 = 8_000;

/// One many-to-one physical-control binding. It is presentation/application
/// configuration, never authoritative world or save state.
#[derive(Clone, Copy, Debug, Eq, Ord, PartialEq, PartialOrd)]
pub struct InputBinding {
    pub control: DeviceControl,
    pub action: SemanticAction,
}

impl InputBinding {
    #[must_use]
    pub const fn new(control: DeviceControl, action: SemanticAction) -> Self {
        Self { control, action }
    }
}

/// A canonicalized collection of bindings. Duplicate exact mappings are removed
/// so one physical edge can never generate duplicate semantic edges.
#[derive(Clone, Debug, Default, Eq, PartialEq)]
pub struct InputBindings {
    bindings: Vec<InputBinding>,
}

impl InputBindings {
    #[must_use]
    pub fn new<I>(bindings: I) -> Self
    where
        I: IntoIterator<Item = InputBinding>,
    {
        let mut bindings: Vec<_> = bindings.into_iter().collect();
        bindings.sort_unstable();
        bindings.dedup();
        Self { bindings }
    }

    #[must_use]
    pub fn entries(&self) -> &[InputBinding] {
        &self.bindings
    }

    fn actions_for(&self, control: DeviceControl) -> impl Iterator<Item = SemanticAction> + '_ {
        self.bindings
            .iter()
            .filter(move |binding| controls_match(binding.control, control))
            .map(|binding| binding.action)
    }
}

/// Stateful physical-to-semantic translator. It preserves input-edge order and
/// keeps an action held until every bound physical control that currently
/// contributes to it has been released.
#[derive(Clone, Debug, Default, Eq, PartialEq)]
pub struct SemanticInput {
    bindings: InputBindings,
    held_controls: BTreeSet<DeviceControl>,
    held_actions: BTreeSet<SemanticAction>,
    pending_pressed_actions: BTreeSet<SemanticAction>,
}

impl SemanticInput {
    #[must_use]
    pub fn new(bindings: InputBindings) -> Self {
        Self {
            bindings,
            held_controls: BTreeSet::new(),
            held_actions: BTreeSet::new(),
            pending_pressed_actions: BTreeSet::new(),
        }
    }

    #[must_use]
    pub fn bindings(&self) -> &InputBindings {
        &self.bindings
    }

    #[must_use]
    pub fn is_held(&self, action: SemanticAction) -> bool {
        self.held_actions.contains(&action)
    }

    /// Captures device-independent held actions for exactly one later
    /// simulation tick. This is the only input value a local gameplay loop
    /// receives; raw controls and host-event order stay below this boundary.
    #[must_use]
    pub fn take_action_state(&mut self) -> ActionState {
        let state = ActionState::from_held_and_pressed(
            self.held_actions.iter().copied(),
            self.pending_pressed_actions.iter().copied(),
        );
        self.pending_pressed_actions.clear();
        state
    }

    /// Converts raw normalized events into semantic edges. The current local
    /// controller profile deterministically projects only its standardized left
    /// stick through a hysteresis band; gameplay sees only the resulting
    /// device-free actions.
    pub fn process_device_events<I>(&mut self, events: I) -> Vec<ActionEdge>
    where
        I: IntoIterator<Item = DeviceInputEvent>,
    {
        let mut edges = Vec::new();
        for event in events {
            match event {
                DeviceInputEvent::Pressed(control) => self.press(control, &mut edges),
                DeviceInputEvent::Released(control) => self.release(control, &mut edges),
                DeviceInputEvent::AxisValue { control, value } => {
                    self.update_axis(control, value, &mut edges)
                }
                DeviceInputEvent::ControllerDisconnected { controller } => {
                    self.release_controller(controller, &mut edges)
                }
            }
        }
        edges
    }

    fn press(&mut self, control: DeviceControl, edges: &mut Vec<ActionEdge>) {
        if !self.held_controls.insert(control) {
            return;
        }
        let actions: Vec<_> = self.bindings.actions_for(control).collect();
        for action in actions {
            if self.held_actions.insert(action) {
                edges.push(ActionEdge::Pressed(action));
                self.pending_pressed_actions.insert(action);
            }
        }
    }

    fn release(&mut self, control: DeviceControl, edges: &mut Vec<ActionEdge>) {
        if !self.held_controls.remove(&control) {
            return;
        }
        let actions: Vec<_> = self.bindings.actions_for(control).collect();
        for action in actions {
            let still_contributed = self.held_controls.iter().copied().any(|held_control| {
                self.bindings
                    .actions_for(held_control)
                    .any(|mapped_action| mapped_action == action)
            });
            if !still_contributed && self.held_actions.remove(&action) {
                edges.push(ActionEdge::Released(action));
            }
        }
    }

    fn update_axis(&mut self, control: DeviceControl, value: i16, edges: &mut Vec<ActionEdge>) {
        let DeviceControl::ControllerAxis { controller, axis } = control else {
            return;
        };
        let negative = DeviceControl::ControllerAxisDirection {
            controller,
            axis,
            direction: AxisDirection::Negative,
        };
        let positive = DeviceControl::ControllerAxisDirection {
            controller,
            axis,
            direction: AxisDirection::Positive,
        };
        let desired = if value <= -CONTROLLER_AXIS_ENTER_THRESHOLD {
            Some(negative)
        } else if value >= CONTROLLER_AXIS_ENTER_THRESHOLD {
            Some(positive)
        } else if (-CONTROLLER_AXIS_EXIT_THRESHOLD..=CONTROLLER_AXIS_EXIT_THRESHOLD)
            .contains(&value)
        {
            None
        } else if self.held_controls.contains(&negative) {
            Some(negative)
        } else if self.held_controls.contains(&positive) {
            Some(positive)
        } else {
            None
        };

        for existing in [negative, positive] {
            if Some(existing) != desired && self.held_controls.contains(&existing) {
                self.release(existing, edges);
            }
        }
        if let Some(desired) = desired {
            self.press(desired, edges);
        }
    }

    fn release_controller(&mut self, controller: u32, edges: &mut Vec<ActionEdge>) {
        let controls: Vec<_> = self
            .held_controls
            .iter()
            .copied()
            .filter(|control| control.controller_id() == Some(controller))
            .collect();
        for control in controls {
            self.release(control, edges);
        }
    }
}

fn controls_match(binding: DeviceControl, reported: DeviceControl) -> bool {
    match (binding, reported) {
        (
            DeviceControl::ControllerButton {
                controller: binding_controller,
                button: binding_button,
            },
            DeviceControl::ControllerButton {
                controller: reported_controller,
                button: reported_button,
            },
        ) => {
            (binding_controller == DeviceControl::ANY_CONTROLLER
                || binding_controller == reported_controller)
                && binding_button == reported_button
        }
        (
            DeviceControl::ControllerAxis {
                controller: binding_controller,
                axis: binding_axis,
            },
            DeviceControl::ControllerAxis {
                controller: reported_controller,
                axis: reported_axis,
            },
        ) => {
            (binding_controller == DeviceControl::ANY_CONTROLLER
                || binding_controller == reported_controller)
                && binding_axis == reported_axis
        }
        (
            DeviceControl::ControllerAxisDirection {
                controller: binding_controller,
                axis: binding_axis,
                direction: binding_direction,
            },
            DeviceControl::ControllerAxisDirection {
                controller: reported_controller,
                axis: reported_axis,
                direction: reported_direction,
            },
        ) => {
            (binding_controller == DeviceControl::ANY_CONTROLLER
                || binding_controller == reported_controller)
                && binding_axis == reported_axis
                && binding_direction == reported_direction
        }
        _ => binding == reported,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn several_controls_can_hold_one_action_without_a_spurious_release() {
        let keyboard = DeviceControl::KeyboardKey(4);
        let controller = DeviceControl::ControllerButton {
            controller: 0,
            button: crate::platform::input_backend::StandardControllerButton::South,
        };
        let mut input = SemanticInput::new(InputBindings::new([
            InputBinding::new(keyboard, SemanticAction::Confirm),
            InputBinding::new(controller, SemanticAction::Confirm),
        ]));

        assert_eq!(
            input.process_device_events([DeviceInputEvent::Pressed(keyboard)]),
            vec![ActionEdge::Pressed(SemanticAction::Confirm)]
        );
        assert!(input.is_held(SemanticAction::Confirm));
        assert!(
            input
                .process_device_events([DeviceInputEvent::Pressed(controller)])
                .is_empty()
        );
        assert!(
            input
                .process_device_events([DeviceInputEvent::Released(keyboard)])
                .is_empty()
        );
        assert!(input.is_held(SemanticAction::Confirm));
        assert_eq!(
            input.process_device_events([DeviceInputEvent::Released(controller)]),
            vec![ActionEdge::Released(SemanticAction::Confirm)]
        );
        assert!(!input.is_held(SemanticAction::Confirm));
    }

    #[test]
    fn duplicate_bindings_and_duplicate_device_edges_are_canonicalized() {
        let control = DeviceControl::KeyboardKey(44);
        let bindings = InputBindings::new([
            InputBinding::new(control, SemanticAction::Confirm),
            InputBinding::new(control, SemanticAction::Confirm),
        ]);
        assert_eq!(bindings.entries().len(), 1);

        let mut input = SemanticInput::new(bindings);
        assert_eq!(
            input.process_device_events([
                DeviceInputEvent::Pressed(control),
                DeviceInputEvent::Pressed(control),
            ]),
            vec![ActionEdge::Pressed(SemanticAction::Confirm)]
        );
    }

    #[test]
    fn a_press_released_before_the_tick_is_retained_once_as_a_press_snapshot() {
        let control = DeviceControl::KeyboardKey(44);
        let mut input = SemanticInput::new(InputBindings::new([InputBinding::new(
            control,
            SemanticAction::Attack,
        )]));

        input.process_device_events([
            DeviceInputEvent::Pressed(control),
            DeviceInputEvent::Released(control),
        ]);

        let first_tick = input.take_action_state();
        assert!(!first_tick.is_held(SemanticAction::Attack));
        assert!(first_tick.was_pressed(SemanticAction::Attack));
        assert!(
            !input
                .take_action_state()
                .was_pressed(SemanticAction::Attack)
        );
    }
}
