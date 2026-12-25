//! Public API regression coverage for dependency-free platform service boundaries.

use procedural_snes_plus_game::platform::{
    PlatformServices,
    audio_backend::{AudioBackend, AudioCommand},
    clock::MonotonicClock,
    headless::HeadlessPlatform,
    input_backend::{DeviceControl, DeviceInputEvent, InputBackend, StandardControllerAxis},
    mock::MockPlatform,
};

#[test]
fn headless_services_require_no_events_or_device_timing() {
    let mut platform = HeadlessPlatform::new();
    assert_eq!(platform.clock().elapsed_micros(), 0);
    assert!(platform.input_mut().drain_events().is_empty());

    platform.advance_presentation_micros(16_667);
    assert_eq!(platform.clock().elapsed_micros(), 16_667);
    assert!(platform.input_mut().drain_events().is_empty());
}

#[test]
fn mock_services_preserve_explicit_input_order_and_record_audio() {
    let mut platform = MockPlatform::new();
    let first = DeviceInputEvent::Pressed(DeviceControl::KeyboardKey(4));
    let second = DeviceInputEvent::AxisValue {
        control: DeviceControl::ControllerAxis {
            controller: 0,
            axis: StandardControllerAxis::LeftY,
        },
        value: -12_345,
    };
    platform.queue_input(first);
    platform.queue_input(second);
    platform.clock_mut().advance_micros(500);
    platform.audio_mut().submit(AudioCommand::PlayOneShot {
        cue_id: "ui.confirm".to_owned(),
        gain_millibels: -300,
    });

    assert_eq!(platform.clock().elapsed_micros(), 500);
    assert_eq!(platform.input_mut().drain_events(), vec![first, second]);
    assert!(platform.input_mut().drain_events().is_empty());
    assert_eq!(platform.audio_mut().commands().len(), 1);
}
