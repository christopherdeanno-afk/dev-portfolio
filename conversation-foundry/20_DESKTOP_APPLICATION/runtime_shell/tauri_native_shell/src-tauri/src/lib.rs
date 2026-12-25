//! Production Tauri shell source for Conversation Foundry Pass 10.
//!
//! Pass 10 implements the Rust-side long-lived Python sidecar supervisor source.
//! The source is deliberately evidence-scoped: this workspace has no Rust/Cargo
//! toolchain, so compilation/native runtime behavior is not claimed here.  The
//! lightweight development host exercises the same Python operation contract
//! without replacing this production host.

use std::{
    collections::HashMap,
    sync::{
        atomic::{AtomicBool, AtomicU64, Ordering},
        Arc,
    },
};

use serde_json::{json, Value};
use tauri::{async_runtime::Mutex, AppHandle, State};
use tauri_plugin_shell::{
    process::{CommandChild, CommandEvent},
    ShellExt,
};
use tokio::sync::oneshot;

const SIDECAR_NAME: &str = "conversation-foundry-sidecar";
const PROTOCOL_NAME: &str = "conversation_foundry.desktop_ipc";
const PROTOCOL_VERSION: u64 = 1;
const MAX_REQUEST_BYTES: usize = 1_048_576;
const MAX_OPERATION_CHARS: usize = 128;

type PendingResult = Result<Value, String>;
type PendingSender = oneshot::Sender<PendingResult>;
type PendingMap = Arc<Mutex<HashMap<String, PendingSender>>>;

struct SidecarRuntime {
    child: Option<CommandChild>,
    pending: PendingMap,
    alive: Arc<AtomicBool>,
}

impl Default for SidecarRuntime {
    fn default() -> Self {
        Self {
            child: None,
            pending: Arc::new(Mutex::new(HashMap::new())),
            alive: Arc::new(AtomicBool::new(false)),
        }
    }
}

impl Drop for SidecarRuntime {
    fn drop(&mut self) {
        if let Some(child) = self.child.take() {
            let _ = child.kill();
        }
    }
}

#[derive(Default)]
struct SidecarState {
    runtime: Mutex<SidecarRuntime>,
    request_counter: AtomicU64,
}

async fn fail_pending(pending: &PendingMap, message: &str) {
    let senders: Vec<PendingSender> = {
        let mut guard = pending.lock().await;
        guard.drain().map(|(_, sender)| sender).collect()
    };
    for sender in senders {
        let _ = sender.send(Err(message.to_string()));
    }
}

fn decode_response(line: &[u8]) -> Result<(String, PendingResult), String> {
    let payload: Value = serde_json::from_slice(line)
        .map_err(|error| format!("sidecar emitted invalid JSON: {error}"))?;
    let object = payload
        .as_object()
        .ok_or_else(|| "sidecar response must be a JSON object".to_string())?;

    if object.get("protocol").and_then(Value::as_str) != Some(PROTOCOL_NAME) {
        return Err("sidecar protocol name mismatch".to_string());
    }
    if object.get("version").and_then(Value::as_u64) != Some(PROTOCOL_VERSION) {
        return Err("sidecar protocol version mismatch".to_string());
    }

    let request_id = object
        .get("request_id")
        .and_then(Value::as_str)
        .filter(|value| !value.is_empty())
        .ok_or_else(|| "sidecar response lacks a valid request_id".to_string())?
        .to_string();

    match object.get("status").and_then(Value::as_str) {
        Some("success") => Ok((
            request_id,
            Ok(object.get("result").cloned().unwrap_or(Value::Null)),
        )),
        Some("error") => {
            let error = object.get("error").and_then(Value::as_object);
            let code = error
                .and_then(|value| value.get("code"))
                .and_then(Value::as_str)
                .unwrap_or("sidecar_error");
            let message = error
                .and_then(|value| value.get("message"))
                .and_then(Value::as_str)
                .unwrap_or("sidecar operation failed");
            Ok((request_id, Err(format!("{code}: {message}"))))
        }
        _ => Err("sidecar response has an unsupported status".to_string()),
    }
}

async fn start_sidecar(app: &AppHandle, runtime: &mut SidecarRuntime) -> Result<(), String> {
    if runtime.child.is_some() && runtime.alive.load(Ordering::Acquire) {
        return Ok(());
    }

    if let Some(child) = runtime.child.take() {
        let _ = child.kill();
    }
    fail_pending(&runtime.pending, "sidecar restarted before response").await;

    let pending: PendingMap = Arc::new(Mutex::new(HashMap::new()));
    let alive = Arc::new(AtomicBool::new(true));
    let sidecar = app
        .shell()
        .sidecar(SIDECAR_NAME)
        .map_err(|error| format!("failed to resolve bundled sidecar: {error}"))?;
    let (mut events, child) = sidecar
        .spawn()
        .map_err(|error| format!("failed to spawn bundled sidecar: {error}"))?;

    runtime.child = Some(child);
    runtime.pending = pending.clone();
    runtime.alive = alive.clone();

    tauri::async_runtime::spawn(async move {
        while let Some(event) = events.recv().await {
            match event {
                CommandEvent::Stdout(line) => match decode_response(&line) {
                    Ok((request_id, result)) => {
                        let sender = pending.lock().await.remove(&request_id);
                        if let Some(sender) = sender {
                            let _ = sender.send(result);
                        } else {
                            eprintln!("Conversation Foundry sidecar returned unknown request_id: {request_id}");
                        }
                    }
                    Err(message) => {
                        alive.store(false, Ordering::Release);
                        fail_pending(&pending, &format!("sidecar protocol failure: {message}")).await;
                        break;
                    }
                },
                CommandEvent::Stderr(line) => {
                    eprintln!(
                        "Conversation Foundry sidecar stderr: {}",
                        String::from_utf8_lossy(&line)
                    );
                }
                CommandEvent::Error(message) => {
                    alive.store(false, Ordering::Release);
                    fail_pending(&pending, &format!("sidecar process error: {message}")).await;
                    break;
                }
                CommandEvent::Terminated(payload) => {
                    alive.store(false, Ordering::Release);
                    fail_pending(
                        &pending,
                        &format!("sidecar terminated before response: {:?}", payload.code),
                    )
                    .await;
                    break;
                }
                _ => {}
            }
        }
        alive.store(false, Ordering::Release);
        fail_pending(&pending, "sidecar event stream ended").await;
    });

    Ok(())
}

#[tauri::command]
async fn call_engine(
    app: AppHandle,
    state: State<'_, SidecarState>,
    operation: String,
    params: Value,
) -> Result<Value, String> {
    if operation.is_empty() || operation.chars().count() > MAX_OPERATION_CHARS {
        return Err(format!(
            "operation must be a non-empty string <= {MAX_OPERATION_CHARS} characters"
        ));
    }
    if !params.is_object() {
        return Err("params must be a JSON object".to_string());
    }

    let sequence = state.request_counter.fetch_add(1, Ordering::Relaxed) + 1;
    let request_id = format!("tauri-{sequence}");
    let mut request = serde_json::to_vec(&json!({
        "protocol": PROTOCOL_NAME,
        "version": PROTOCOL_VERSION,
        "request_id": request_id,
        "operation": operation,
        "params": params,
    }))
    .map_err(|error| format!("failed to encode sidecar request: {error}"))?;
    request.push(b'\n');
    if request.len() > MAX_REQUEST_BYTES {
        return Err(format!("sidecar request exceeds {MAX_REQUEST_BYTES} bytes"));
    }

    let (sender, receiver) = oneshot::channel::<PendingResult>();
    {
        let mut runtime = state.runtime.lock().await;
        start_sidecar(&app, &mut runtime).await?;
        runtime.pending.lock().await.insert(request_id.clone(), sender);

        let write_result = runtime
            .child
            .as_mut()
            .ok_or_else(|| "sidecar supervisor has no live child".to_string())?
            .write(&request)
            .map_err(|error| format!("failed to write sidecar request: {error}"));

        if let Err(error) = write_result {
            runtime.pending.lock().await.remove(&request_id);
            runtime.alive.store(false, Ordering::Release);
            if let Some(child) = runtime.child.take() {
                let _ = child.kill();
            }
            return Err(error);
        }
    }

    receiver
        .await
        .map_err(|_| "sidecar response channel closed unexpectedly".to_string())?
}

#[tauri::command]
fn desktop_shell_status() -> Value {
    json!({
        "status": "production_bridge_source_present_native_build_unverified",
        "python_sidecar_protocol": PROTOCOL_NAME,
        "python_sidecar_protocol_version": PROTOCOL_VERSION,
        "call_engine_registered": true,
        "long_lived_sidecar_supervisor_source_present": true,
        "native_build_verified_in_pass_10": false
    })
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_shell::init())
        .manage(SidecarState::default())
        .invoke_handler(tauri::generate_handler![desktop_shell_status, call_engine])
        .run(tauri::generate_context!())
        .expect("error while running Conversation Foundry desktop shell");
}
