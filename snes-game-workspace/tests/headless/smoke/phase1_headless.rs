//! End-to-end executable proof for the Phase 1 headless runtime spine.

use std::process::Command;

const HEADLESS_BINARY: &str = env!("CARGO_BIN_EXE_procedural-snes-plus-headless");
const SIX_HUNDRED_TICK_HASH: &str =
    "aa64b1952c2d52cd3d4ed9a6719e68ea3a5f29add847f69847ffbf70ce8378ca";

#[test]
fn headless_binary_runs_exact_ticks_without_host_devices() {
    let output = Command::new(HEADLESS_BINARY)
        .args(["--ticks", "600"])
        .output()
        .expect("headless executable starts without a display, audio device, or network");

    assert!(output.status.success());
    assert_eq!(
        String::from_utf8(output.stdout).expect("headless output is UTF-8"),
        format!(
            "mode=headless\nticks=600\nstate_hash_schema=1\nstate_hash={SIX_HUNDRED_TICK_HASH}\n"
        )
    );
    assert!(output.stderr.is_empty());
}

#[test]
fn headless_startup_failure_returns_the_documented_exit_code() {
    let output = Command::new(HEADLESS_BINARY)
        .arg("--fail-startup")
        .output()
        .expect("headless executable starts");

    assert_eq!(output.status.code(), Some(70));
    assert!(String::from_utf8(output.stdout).unwrap().is_empty());
    assert!(
        String::from_utf8(output.stderr)
            .unwrap()
            .contains("startup failure was explicitly requested")
    );
}
