//! SDL3-to-device-event translation kept behind the optional platform feature.

use super::{DeviceControl, DeviceInputEvent, StandardControllerAxis, StandardControllerButton};

/// Converts an SDL3 key event to the project-owned physical-device event shape.
/// SDL scancodes are retained as raw physical identifiers; semantic action
/// mapping remains a later, separate layer.
pub fn normalize_sdl3_event(event: &sdl3::event::Event) -> Option<DeviceInputEvent> {
    match event {
        sdl3::event::Event::KeyDown {
            scancode: Some(scancode),
            ..
        } => Some(DeviceInputEvent::Pressed(DeviceControl::KeyboardKey(
            *scancode as u16,
        ))),
        sdl3::event::Event::KeyUp {
            scancode: Some(scancode),
            ..
        } => Some(DeviceInputEvent::Released(DeviceControl::KeyboardKey(
            *scancode as u16,
        ))),
        sdl3::event::Event::ControllerButtonDown { which, button, .. } => standard_button(*button)
            .map(|button| {
                DeviceInputEvent::Pressed(DeviceControl::ControllerButton {
                    controller: *which,
                    button,
                })
            }),
        sdl3::event::Event::ControllerButtonUp { which, button, .. } => standard_button(*button)
            .map(|button| {
                DeviceInputEvent::Released(DeviceControl::ControllerButton {
                    controller: *which,
                    button,
                })
            }),
        sdl3::event::Event::ControllerAxisMotion {
            which, axis, value, ..
        } => standard_axis(*axis).map(|axis| DeviceInputEvent::AxisValue {
            control: DeviceControl::ControllerAxis {
                controller: *which,
                axis,
            },
            value: *value,
        }),
        sdl3::event::Event::ControllerDeviceRemoved { which, .. } => {
            Some(DeviceInputEvent::ControllerDisconnected { controller: *which })
        }
        _ => None,
    }
}

fn standard_button(button: sdl3::gamepad::Button) -> Option<StandardControllerButton> {
    use sdl3::gamepad::Button;

    Some(match button {
        // SDL's canonical south/east names become A/B on Xbox-style pads.
        Button::South => StandardControllerButton::South,
        Button::East => StandardControllerButton::East,
        Button::Start => StandardControllerButton::Start,
        Button::DPadUp => StandardControllerButton::DPadUp,
        Button::DPadDown => StandardControllerButton::DPadDown,
        Button::DPadLeft => StandardControllerButton::DPadLeft,
        Button::DPadRight => StandardControllerButton::DPadRight,
        _ => return None,
    })
}

fn standard_axis(axis: sdl3::gamepad::Axis) -> Option<StandardControllerAxis> {
    use sdl3::gamepad::Axis;

    Some(match axis {
        Axis::LeftX => StandardControllerAxis::LeftX,
        Axis::LeftY => StandardControllerAxis::LeftY,
        _ => return None,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn standard_xbox_style_button_and_stick_events_are_normalized() {
        let south = sdl3::event::Event::ControllerButtonDown {
            timestamp: 0,
            which: 71,
            button: sdl3::gamepad::Button::South,
        };
        assert_eq!(
            normalize_sdl3_event(&south),
            Some(DeviceInputEvent::Pressed(DeviceControl::ControllerButton {
                controller: 71,
                button: StandardControllerButton::South,
            }))
        );

        let left_x = sdl3::event::Event::ControllerAxisMotion {
            timestamp: 0,
            which: 71,
            axis: sdl3::gamepad::Axis::LeftX,
            value: 14_000,
        };
        assert_eq!(
            normalize_sdl3_event(&left_x),
            Some(DeviceInputEvent::AxisValue {
                control: DeviceControl::ControllerAxis {
                    controller: 71,
                    axis: StandardControllerAxis::LeftX,
                },
                value: 14_000,
            })
        );
    }

    #[test]
    fn unsupported_gamepad_controls_do_not_leak_raw_identifiers_upward() {
        let right_trigger = sdl3::event::Event::ControllerAxisMotion {
            timestamp: 0,
            which: 71,
            axis: sdl3::gamepad::Axis::TriggerRight,
            value: 20_000,
        };
        assert_eq!(normalize_sdl3_event(&right_trigger), None);
        let removed = sdl3::event::Event::ControllerDeviceRemoved {
            timestamp: 0,
            which: 71,
        };
        assert_eq!(
            normalize_sdl3_event(&removed),
            Some(DeviceInputEvent::ControllerDisconnected { controller: 71 })
        );
    }
}
