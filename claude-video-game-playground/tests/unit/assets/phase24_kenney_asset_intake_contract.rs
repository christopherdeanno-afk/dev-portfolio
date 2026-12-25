use std::{path::PathBuf, process::Command};

#[test]
fn kenney_starter_sources_have_verified_ids_provenance_hashes_and_png_metadata() {
    let project_root = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let report = Command::new("python3")
        .arg(project_root.join("tools/asset_pipeline/src/verify_valdoth_kenney_starter_assets.py"))
        .current_dir(&project_root)
        .output()
        .expect("Python 3 launches the source-asset verification tool");
    assert!(
        report.status.success(),
        "{}",
        String::from_utf8_lossy(&report.stderr)
    );
    assert!(
        String::from_utf8_lossy(&report.stdout).contains("verified 5 Kenney starter source assets")
    );
}
