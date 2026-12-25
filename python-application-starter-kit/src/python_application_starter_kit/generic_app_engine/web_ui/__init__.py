"""Small, local-first standard-library browser UI for the generic engine."""

from __future__ import annotations

import html
import ipaddress
import json
import secrets
import shutil
import tempfile
import threading
import webbrowser
from email.parser import BytesParser
from email.policy import default as email_policy
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, BinaryIO
from urllib.parse import parse_qs, quote, urlparse

from python_application_starter_kit.generic_app_engine.attachments import (
    AttachmentError,
    AttachmentIntegrityError,
    AttachmentNotFoundError,
    AttachmentPolicyError,
)
from python_application_starter_kit.generic_app_engine.configuration.models import (
    EntityDefinition,
    FieldDefinition,
)
from python_application_starter_kit.generic_app_engine.repositories import (
    RecordNotFoundError,
    RelationshipDeleteRestrictedError,
    RepositoryError,
)
from python_application_starter_kit.generic_app_engine.services import (
    GenericApplication,
    UnknownEntityError,
)
from python_application_starter_kit.generic_app_engine.validation import ValidationError

_THEME_COLORS = {
    "clean_light": {"background": "#f6f7f9", "surface": "#ffffff", "text": "#17202a", "muted": "#667085", "accent": "#2457d6", "border": "#d0d5dd", "danger": "#b42318"},
    "dark_console": {"background": "#101418", "surface": "#182026", "text": "#e6edf3", "muted": "#9aa7b2", "accent": "#4cc2ff", "border": "#34404a", "danger": "#ff6b6b"},
    "blue_business": {"background": "#eef4fb", "surface": "#ffffff", "text": "#14213d", "muted": "#5c677d", "accent": "#0057b8", "border": "#b8cbe0", "danger": "#a61b1b"},
    "warm_personal": {"background": "#faf5ef", "surface": "#fffdf9", "text": "#3f3028", "muted": "#7a6559", "accent": "#a34f2b", "border": "#dac8b8", "danger": "#a12828"},
    "high_contrast": {"background": "#000000", "surface": "#000000", "text": "#ffffff", "muted": "#ffffff", "accent": "#ffff00", "border": "#ffffff", "danger": "#ff6b6b"},
}
_IMAGE_PREVIEW_MIMES = {"image/png", "image/jpeg", "image/gif", "image/webp"}

# Browser limits are deliberately independent from the CLI/storage policy. The
# CLI may accept larger configured files; the built-in development server stays
# conservative even when a configuration permits very large binaries.
WEB_MAX_REQUEST_BYTES = 128 * 1024 * 1024
WEB_MAX_FILE_BYTES = 64 * 1024 * 1024
WEB_MAX_FILES = 20
WEB_MAX_FIELD_BYTES = 1024 * 1024
_STREAM_CHUNK_BYTES = 64 * 1024
_HEADER_LIMIT_BYTES = 64 * 1024


class WebUIError(RuntimeError):
    pass


class WebSecurityError(WebUIError):
    pass


class _LimitedReader:
    """Read at most a declared number of bytes and support parser pushback."""

    def __init__(self, source: BinaryIO, length: int) -> None:
        if length < 0:
            raise WebUIError("invalid negative Content-Length")
        self.source = source
        self.remaining = length
        self.buffer = bytearray()

    def read(self, size: int) -> bytes:
        if size < 0:
            raise WebUIError("streaming parser requires bounded reads")
        if size == 0:
            return b""
        output = bytearray()
        if self.buffer:
            take = min(size, len(self.buffer))
            output.extend(self.buffer[:take])
            del self.buffer[:take]
            size -= take
        if size and self.remaining:
            requested = min(size, self.remaining)
            chunk = self.source.read(requested)
            if not chunk:
                raise WebUIError("request body ended before Content-Length")
            self.remaining -= len(chunk)
            output.extend(chunk)
        return bytes(output)

    def readline(self, limit: int) -> bytes:
        if limit < 1:
            raise WebUIError("invalid line limit")
        output = bytearray()
        while len(output) < limit:
            byte = self.read(1)
            if not byte:
                break
            output.extend(byte)
            if output.endswith(b"\n"):
                break
        if len(output) >= limit and not output.endswith(b"\n"):
            raise WebUIError("multipart header line is too long")
        return bytes(output)

    def unread(self, data: bytes) -> None:
        if data:
            self.buffer[:0] = data


def _styles(theme_name: str) -> str:
    colors = _THEME_COLORS.get(theme_name, _THEME_COLORS["clean_light"])
    return f"""
:root {{ color-scheme: {'dark' if theme_name == 'dark_console' else 'light'}; --background:{colors['background']}; --surface:{colors['surface']}; --text:{colors['text']}; --muted:{colors['muted']}; --accent:{colors['accent']}; --border:{colors['border']}; --danger:{colors['danger']}; }}
* {{ box-sizing:border-box; }} body {{ margin:0; font-family:system-ui,sans-serif; background:var(--background); color:var(--text); }}
header {{ background:var(--surface); border-bottom:1px solid var(--border); padding:1rem 1.5rem; }} header h1 {{ margin:0; font-size:1.35rem; }}
nav {{ margin-top:.7rem; display:flex; flex-wrap:wrap; gap:.5rem; }} main {{ max-width:1200px; margin:0 auto; padding:1.5rem; }} a {{ color:var(--accent); }}
.button,button {{ display:inline-block; border:1px solid var(--accent); background:var(--accent); color:white; padding:.55rem .8rem; border-radius:.35rem; text-decoration:none; cursor:pointer; }}
.button.secondary {{ background:var(--surface); color:var(--accent); }} button.danger {{ background:var(--danger); border-color:var(--danger); }}
.card {{ background:var(--surface); border:1px solid var(--border); border-radius:.5rem; padding:1rem; margin-bottom:1rem; }}
table {{ width:100%; border-collapse:collapse; background:var(--surface); }} th,td {{ border:1px solid var(--border); padding:.55rem; text-align:left; vertical-align:top; }} th {{ background:var(--background); }}
.form-row {{ margin-bottom:1rem; }} label {{ display:block; font-weight:650; margin-bottom:.3rem; }} input,textarea,select {{ width:100%; border:1px solid var(--border); border-radius:.35rem; padding:.55rem; background:var(--surface); color:var(--text); }}
input[type=checkbox] {{ width:auto; }} input[type=file] {{ padding:.4rem; }} textarea {{ min-height:8rem; resize:vertical; }}
.help,.muted {{ color:var(--muted); font-size:.9rem; }} .error {{ border-left:.35rem solid var(--danger); }} .actions {{ display:flex; flex-wrap:wrap; gap:.5rem; align-items:center; }}
.search {{ display:flex; gap:.5rem; margin-bottom:1rem; }} .search input {{ flex:1; }} pre {{ white-space:pre-wrap; word-break:break-word; }}
.attachment {{ border:1px solid var(--border); border-radius:.35rem; padding:.75rem; margin:.5rem 0; }} .preview {{ max-width:320px; max-height:240px; display:block; margin:.5rem 0; border:1px solid var(--border); }}
@media (max-width:700px) {{ main {{ padding:.75rem; }} .table-wrap {{ overflow-x:auto; }} }}
"""


def _escape(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, dict)):
        return html.escape(json.dumps(value, ensure_ascii=False))
    return html.escape(str(value))


def _csrf_input(token: str) -> str:
    return f'<input type="hidden" name="_csrf" value="{html.escape(token, quote=True)}">'


def _page(application: GenericApplication, title: str, body: str) -> str:
    links = " ".join(
        f'<a class="button secondary" href="/entity/{quote(entity.name)}">{html.escape(entity.label)}</a>'
        for entity in application.definition.entities
    )
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)} — {html.escape(application.definition.name)}</title><style>{_styles(application.definition.theme)}</style></head><body><header><h1><a href="/" style="color:inherit;text-decoration:none">{html.escape(application.definition.name)}</a></h1><nav>{links}</nav></header><main>{body}</main></body></html>"""


def _attachment_by_value(
    application: GenericApplication, value: Any
) -> dict[str, Any] | None:
    if value in {None, ""}:
        return None
    try:
        return application.attachments.get(int(value))
    except (ValueError, AttachmentError):
        return None


def _preview_allowed(
    application: GenericApplication,
    metadata: dict[str, Any],
) -> bool:
    if metadata["mime_type"] not in _IMAGE_PREVIEW_MIMES:
        return False
    allowed = application.definition.attachments.image_preview
    field_name = metadata.get("field_name")
    if field_name is not None:
        try:
            field = application.definition.entity(str(metadata["entity"])).field(
                str(field_name)
            )
        except KeyError:
            return False
        if field.attachment is not None and field.attachment.preview is not None:
            allowed = field.attachment.preview
    return bool(allowed)


def _field_input(
    application: GenericApplication,
    entity: EntityDefinition,
    field: FieldDefinition,
    value: Any = None,
    *,
    record_id: int | None = None
) -> str:
    name = html.escape(field.name, quote=True)
    label = html.escape(field.label or field.name.replace("_", " ").title())
    required = " required" if field.required else ""
    help_text = f'<div class="help">Type: {html.escape(field.field_type)}</div>'

    if field.field_type == "computed_field":
        return f'<div class="form-row"><label>{label}</label><div class="muted">Computed fields are not editable in this version.</div></div>'
    if field.field_type in {"file", "image"}:
        metadata = _attachment_by_value(application, value)
        current = ""
        if metadata:
            current = (
                '<div class="attachment"><strong>Current:</strong> '
                f'<a href="/attachment/{metadata["_id"]}/download">{html.escape(metadata["original_name"])}</a> '
                f'({metadata["size"]} bytes, {html.escape(metadata["mime_type"])})'
            )
            if field.field_type == "image" and _preview_allowed(application, metadata):
                current += (
                    f'<img class="preview" src="/attachment/{metadata["_id"]}/preview" '
                    'alt="Image preview">'
                )
            if not field.required:
                current += (
                    f'<button class="danger" type="submit" formmethod="post" '
                    f'formaction="/entity/{quote(entity.name)}/{record_id}/attachment/{metadata["_id"]}/delete" '
                    'onclick="return confirm(\'Delete this attachment?\')">'
                    'Delete attachment</button>'
                )
            current += "</div>"
        upload_required = required if metadata is None else ""
        accept = (
            ' accept="image/png,image/jpeg,image/gif,image/webp"'
            if field.field_type == "image"
            else ""
        )
        control = f'{current}<input type="file" name="{name}"{accept}{upload_required}>'
        action = (
            "Upload"
            if metadata is None
            else "Choose a replacement; leave blank to keep the current file"
        )
        help_text = (
            f'<div class="help">{action}. Browser uploads are streamed to temporary '
            "storage and capped independently from CLI attachment limits.</div>"
        )
    elif field.field_type == "relationship":
        relationship = field.relationship
        if relationship is None:
            raise WebUIError(
                f"relationship metadata is missing for {entity.name}.{field.name}"
            )
        options = []
        if not field.required:
            options.append('<option value="">— none —</option>')
        elif value is None:
            options.append('<option value="">— select —</option>')
        for target_value, display_value in application.repository(
            entity.name
        ).relationship_options(field):
            selected = (
                " selected"
                if value is not None and str(value) == str(target_value)
                else ""
            )
            options.append(
                f'<option value="{html.escape(str(target_value), quote=True)}"{selected}>'
                f"{html.escape(display_value)}</option>"
            )
        control = f'<select name="{name}"{required}>{"".join(options)}</select>'
        help_text = (
            f'<div class="help">Relationship: {html.escape(relationship.target_entity)}.'
            f"{html.escape(relationship.target_field)}; displays "
            f"{html.escape(relationship.display_field)}; on delete: "
            f"{html.escape(relationship.on_delete)}</div>"
        )
    elif field.field_type == "long_text":
        control = f'<textarea name="{name}"{required}>{_escape(value)}</textarea>'
    elif field.field_type == "choice":
        options = ['<option value="">— select —</option>']
        for option in field.options:
            selected = " selected" if value == option else ""
            options.append(
                f'<option value="{html.escape(option, quote=True)}"{selected}>'
                f"{html.escape(option)}</option>"
            )
        control = f'<select name="{name}"{required}>{"".join(options)}</select>'
    elif field.field_type == "multi_choice":
        selected_values = set(value or [])
        control = "".join(
            f'<label><input type="checkbox" name="{name}" value="{html.escape(option, quote=True)}"'
            f'{" checked" if option in selected_values else ""}> {html.escape(option)}</label>'
            for option in field.options
        )
    elif field.field_type == "boolean":
        control = (
            f'<input type="checkbox" name="{name}" value="true"'
            f'{" checked" if bool(value) else ""}>'
        )
    else:
        input_type = {
            "integer": "number",
            "decimal": "number",
            "currency": "number",
            "date": "date",
            "datetime": "datetime-local",
            "email": "email",
            "url": "url",
        }.get(field.field_type, "text")
        step = ' step="any"' if field.field_type in {"decimal", "currency"} else ""
        display_value = value
        if field.field_type == "datetime" and isinstance(value, str):
            display_value = value[:16]
        if field.field_type == "tags" and isinstance(value, list):
            display_value = ", ".join(str(item) for item in value)
        control = (
            f'<input type="{input_type}" name="{name}" '
            f'value="{_escape(display_value)}"{step}{required}>'
        )
    return (
        f'<div class="form-row"><label for="{name}">{label}</label>'
        f"{control}{help_text}</div>"
    )


def _display_value(
    application: GenericApplication,
    entity: EntityDefinition,
    field: FieldDefinition,
    value: Any,
) -> str:
    if field.field_type == "relationship":
        label = application.repository(entity.name).relationship_label(field, value)
        return "" if value is None else f"{label} ({value})"
    if field.field_type in {"file", "image"}:
        metadata = _attachment_by_value(application, value)
        return (
            metadata["original_name"]
            if metadata
            else ("[missing attachment]" if value else "")
        )
    return str(value) if value is not None else ""


def _payload_from_form(
    entity: EntityDefinition, values: dict[str, list[str]]
) -> dict[str, Any]:
    payload: dict[str, Any] = {}
    for field in entity.fields:
        if field.field_type in {"computed_field", "file", "image"}:
            continue
        raw_values = values.get(field.name, [])
        if field.field_type == "boolean":
            payload[field.name] = bool(raw_values)
        elif field.field_type == "multi_choice":
            payload[field.name] = raw_values
        elif not raw_values:
            payload[field.name] = None
        else:
            payload[field.name] = None if raw_values[0] == "" else raw_values[0]
    return payload


def _content_disposition(header_bytes: bytes):
    message = BytesParser(policy=email_policy).parsebytes(
        header_bytes + b"\r\n"
    )
    disposition = message.get_content_disposition()
    name = message.get_param("name", header="content-disposition")
    filename = message.get_filename()
    mime_type = message.get_content_type()
    charset = message.get_content_charset() or "utf-8"
    return disposition, name, filename, mime_type, charset


def _copy_part_until_boundary(
    reader: _LimitedReader,
    target: BinaryIO,
    delimiter: bytes,
    *,
    maximum: int,
) -> bool:
    """Copy one multipart part. Return True when the final boundary was read."""

    buffer = bytearray()
    written = 0
    keep = len(delimiter) + 4
    while True:
        if reader.remaining == 0 and not reader.buffer:
            raise WebUIError("multipart form ended before a closing boundary")
        chunk = reader.read(_STREAM_CHUNK_BYTES)
        if not chunk:
            raise WebUIError("multipart form ended before a closing boundary")
        buffer.extend(chunk)
        while True:
            index = buffer.find(delimiter)
            if index < 0:
                safe = max(0, len(buffer) - keep)
                if safe:
                    written += safe
                    if written > maximum:
                        raise WebUIError(
                            f"multipart part exceeds {maximum} bytes"
                        )
                    target.write(buffer[:safe])
                    del buffer[:safe]
                break

            while len(buffer) < index + len(delimiter) + 2:
                more = reader.read(_STREAM_CHUNK_BYTES)
                if not more:
                    raise WebUIError("multipart boundary is truncated")
                buffer.extend(more)
            suffix = bytes(buffer[index + len(delimiter):])
            marker = suffix[:2]
            if marker not in {b"--", b"\r\n"}:
                count = index + 1
                written += count
                if written > maximum:
                    raise WebUIError(
                        f"multipart part exceeds {maximum} bytes"
                    )
                target.write(buffer[:count])
                del buffer[:count]
                continue

            written += index
            if written > maximum:
                raise WebUIError(f"multipart part exceeds {maximum} bytes")
            target.write(buffer[:index])
            remainder = suffix[2:]
            final = marker == b"--"
            if final and remainder.startswith(b"\r\n"):
                remainder = remainder[2:]
            reader.unread(remainder)
            return final


def _parse_multipart_stream(
    source: BinaryIO,
    content_length: int,
    content_type: str,
    *,
    max_request_bytes: int = WEB_MAX_REQUEST_BYTES,
    max_file_bytes: int = WEB_MAX_FILE_BYTES,
    max_files: int = WEB_MAX_FILES,
) -> tuple[
    dict[str, list[str]],
    dict[str, list[tuple[BinaryIO, str, str | None]]],
]:
    """Parse multipart input without buffering attachment bodies in memory."""

    if content_length < 0 or content_length > max_request_bytes:
        raise WebUIError(
            f"form body exceeds browser limit of {max_request_bytes} bytes"
        )
    header = BytesParser(policy=email_policy).parsebytes(
        b"Content-Type: "
        + content_type.encode("latin-1")
        + b"\r\nMIME-Version: 1.0\r\n\r\n"
    )
    boundary_value = header.get_boundary()
    if not boundary_value:
        raise WebUIError("multipart form has no boundary")
    try:
        boundary = boundary_value.encode("ascii")
    except UnicodeEncodeError as exc:
        raise WebUIError("multipart boundary must be ASCII") from exc
    if len(boundary) > 200:
        raise WebUIError("multipart boundary is too long")

    reader = _LimitedReader(source, content_length)
    opening = reader.readline(_HEADER_LIMIT_BYTES)
    if opening not in {b"--" + boundary + b"\r\n", b"--" + boundary + b"--\r\n"}:
        raise WebUIError("multipart form has an invalid opening boundary")
    if opening.endswith(b"--\r\n"):
        return {}, {}

    values: dict[str, list[str]] = {}
    uploads: dict[str, list[tuple[BinaryIO, str, str | None]]] = {}
    opened: list[BinaryIO] = []
    file_count = 0
    delimiter = b"\r\n--" + boundary
    try:
        final = False
        while not final:
            header_lines = bytearray()
            while True:
                line = reader.readline(_HEADER_LIMIT_BYTES)
                if line in {b"\r\n", b"\n"}:
                    break
                if not line:
                    raise WebUIError("multipart headers ended unexpectedly")
                header_lines.extend(line)
                if len(header_lines) > _HEADER_LIMIT_BYTES:
                    raise WebUIError("multipart headers are too large")
            disposition, name, filename, mime_type, charset = _content_disposition(
                bytes(header_lines)
            )
            if disposition != "form-data" or not name:
                raise WebUIError("multipart part lacks a form-data name")

            if filename is not None and filename != "":
                file_count += 1
                if file_count > max_files:
                    raise WebUIError(
                        f"multipart form exceeds browser file-count limit of {max_files}"
                    )
                stream = tempfile.TemporaryFile(mode="w+b")
                opened.append(stream)
                final = _copy_part_until_boundary(
                    reader,
                    stream,
                    delimiter,
                    maximum=max_file_bytes,
                )
                stream.seek(0)
                uploads.setdefault(str(name), []).append(
                    (stream, str(filename), str(mime_type) if mime_type else None)
                )
            else:
                stream = tempfile.TemporaryFile(mode="w+b")
                opened.append(stream)
                final = _copy_part_until_boundary(
                    reader,
                    stream,
                    delimiter,
                    maximum=WEB_MAX_FIELD_BYTES,
                )
                stream.seek(0)
                data = stream.read()
                stream.close()
                opened.remove(stream)
                try:
                    decoded = data.decode(charset)
                except (LookupError, UnicodeDecodeError) as exc:
                    raise WebUIError(
                        f"form field {name!r} is not valid {charset} text"
                    ) from exc
                values.setdefault(str(name), []).append(decoded)
        return values, uploads
    except Exception:
        for stream in opened:
            stream.close()
        raise


def _parse_request_form(
    source: BinaryIO,
    content_length: int,
    content_type: str,
) -> tuple[
    dict[str, list[str]],
    dict[str, list[tuple[BinaryIO, str, str | None]]],
]:
    lowered = content_type.lower()
    if lowered.startswith("application/x-www-form-urlencoded"):
        if content_length > WEB_MAX_FIELD_BYTES:
            raise WebUIError(
                f"URL-encoded form exceeds {WEB_MAX_FIELD_BYTES} bytes"
            )
        reader = _LimitedReader(source, content_length)
        body = bytearray()
        while reader.remaining or reader.buffer:
            body.extend(reader.read(_STREAM_CHUNK_BYTES))
        return parse_qs(body.decode("utf-8"), keep_blank_values=True), {}
    if lowered.startswith("multipart/form-data"):
        return _parse_multipart_stream(source, content_length, content_type)
    raise WebUIError("unsupported form content type")


def _close_uploads(
    uploads: dict[str, list[tuple[BinaryIO, str, str | None]]]
) -> None:
    for items in uploads.values():
        for stream, _, _ in items:
            stream.close()


def _general_attachment_controls(application: GenericApplication) -> str:
    settings = application.definition.attachments
    if not settings.enabled or not settings.general_record_attachments:
        return ""
    return (
        '<div class="form-row"><label>Additional record attachments</label>'
        '<input type="file" name="_general_attachments" multiple>'
        '<div class="help">Up to 20 browser files per request. Browser uploads '
        "are streamed and use conservative browser-specific limits.</div></div>"
    )


def _attachment_list(
    application: GenericApplication,
    entity: EntityDefinition,
    record_id: int,
    csrf_token: str,
) -> str:
    general = [
        item
        for item in application.attachments.list(entity.name, record_id)
        if item["field_name"] is None
    ]
    if not general:
        return (
            '<div class="card"><h3>Additional attachments</h3>'
            '<p class="muted">No general attachments.</p></div>'
        )
    rows = []
    for item in general:
        preview = (
            f'<img class="preview" src="/attachment/{item["_id"]}/preview" '
            'alt="Image preview">'
            if _preview_allowed(application, item)
            else ""
        )
        rows.append(
            '<div class="attachment">'
            f'<a href="/attachment/{item["_id"]}/download"><strong>'
            f'{html.escape(item["original_name"])}</strong></a> '
            f'— {item["size"]} bytes — {html.escape(item["mime_type"])}<br>'
            f'<span class="muted">SHA-256: {html.escape(item["sha256"])}</span>'
            f"{preview}"
            f'<form method="post" action="/entity/{quote(entity.name)}/{record_id}/attachment/{item["_id"]}/delete" '
            f'onsubmit="return confirm(\'Delete this attachment?\')">{_csrf_input(csrf_token)}'
            '<button class="danger" type="submit">Delete attachment</button></form></div>'
        )
    return (
        '<div class="card"><h3>Additional attachments</h3>'
        + "".join(rows)
        + "</div>"
    )


def _is_loopback_host(host: str) -> bool:
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _handler_class(
    application: GenericApplication,
    *,
    csrf_token: str,
) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        server_version = "PythonApplicationStarterKit/0.3.1"

        def log_message(self, format: str, *args: object) -> None:
            print(f"WEB {self.address_string()} - {format % args}")

        def _security_headers(self) -> None:
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; img-src 'self' data:; "
                "style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'",
            )

        def _send(self, status: HTTPStatus, content: str) -> None:
            encoded = content.encode("utf-8")
            self.send_response(status.value)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self._security_headers()
            self.end_headers()
            self.wfile.write(encoded)

        def _request_host(self) -> tuple[str, int]:
            raw = self.headers.get("Host", "")
            parsed = urlparse("//" + raw)
            if not parsed.hostname:
                raise WebSecurityError("INVALID_HOST: Host header is required")
            default_port = int(self.server.server_address[1])
            try:
                port = parsed.port or default_port
            except ValueError as exc:
                raise WebSecurityError("INVALID_HOST: invalid Host port") from exc
            hostname = parsed.hostname.lower()
            socket_host = str(self.connection.getsockname()[0]).lower()
            allowed = {
                str(self.server.server_address[0]).lower(),
                socket_host,
            }
            if any(_is_loopback_host(item) for item in allowed):
                allowed.update({"127.0.0.1", "::1", "localhost"})
            if hostname not in allowed:
                raise WebSecurityError(
                    f"INVALID_HOST: {hostname!r} does not match the server address"
                )
            if port != default_port:
                raise WebSecurityError("INVALID_HOST: Host port does not match server")
            return hostname, port

        def _validate_request_context(self, *, state_changing: bool) -> None:
            host, port = self._request_host()
            if not state_changing:
                return
            origin = self.headers.get("Origin")
            if origin:
                parsed = urlparse(origin)
                origin_port = parsed.port or (443 if parsed.scheme == "https" else 80)
                if (
                    parsed.scheme != "http"
                    or not parsed.hostname
                    or parsed.hostname.lower() != host
                    or origin_port != port
                ):
                    raise WebSecurityError(
                        "CROSS_ORIGIN_REQUEST_REJECTED: Origin does not match Host"
                    )

        def _send_file(self, attachment_id: int, *, preview: bool) -> None:
            metadata = application.attachments.get(attachment_id)
            if preview and not _preview_allowed(application, metadata):
                raise AttachmentPolicyError(
                    "ATTACHMENT_PREVIEW_DISABLED: preview is disabled by application or field policy"
                )
            path = application.attachments.path_for(attachment_id)
            self.send_response(HTTPStatus.OK.value)
            self.send_header(
                "Content-Type",
                metadata["mime_type"] if preview else "application/octet-stream",
            )
            disposition = "inline" if preview else "attachment"
            safe = metadata["original_name"].replace('"', "'")
            self.send_header(
                "Content-Disposition", f'{disposition}; filename="{safe}"'
            )
            self.send_header("Content-Length", str(path.stat().st_size))
            self.send_header("Cache-Control", "no-store")
            self._security_headers()
            self.end_headers()
            with path.open("rb") as handle:
                shutil.copyfileobj(handle, self.wfile, _STREAM_CHUNK_BYTES)

        def _redirect(self, location: str) -> None:
            self.send_response(HTTPStatus.SEE_OTHER.value)
            self.send_header("Location", location)
            self._security_headers()
            self.end_headers()

        def _error(self, status: HTTPStatus, message: str) -> None:
            body = (
                '<div class="card error"><h2>Error</h2>'
                f"<pre>{html.escape(message)}</pre>"
                '<p><a class="button secondary" href="/">Return home</a></p></div>'
            )
            self._send(status, _page(application, "Error", body))

        def _entity(self, name: str) -> EntityDefinition:
            try:
                return application.definition.entity(name)
            except KeyError as exc:
                raise UnknownEntityError(name) from exc

        def do_GET(self) -> None:  # noqa: N802
            try:
                self._validate_request_context(state_changing=False)
                self._get()
            except WebSecurityError as exc:
                self._error(HTTPStatus.FORBIDDEN, str(exc))
            except (
                UnknownEntityError,
                RecordNotFoundError,
                AttachmentNotFoundError,
            ) as exc:
                self._error(HTTPStatus.NOT_FOUND, str(exc))
            except (AttachmentPolicyError, AttachmentIntegrityError) as exc:
                self._error(HTTPStatus.CONFLICT, str(exc))
            except Exception as exc:  # noqa: BLE001
                self._error(HTTPStatus.INTERNAL_SERVER_ERROR, str(exc))

        def _get(self) -> None:
            parsed = urlparse(self.path)
            parts = [part for part in parsed.path.split("/") if part]
            if (
                len(parts) == 3
                and parts[0] == "attachment"
                and parts[2] in {"download", "preview"}
            ):
                self._send_file(int(parts[1]), preview=parts[2] == "preview")
                return
            if not parts:
                cards = "".join(
                    f'<div class="card"><h2>{html.escape(entity.label)}</h2>'
                    f'<p><a class="button" href="/entity/{quote(entity.name)}">Open</a></p></div>'
                    for entity in application.definition.entities
                )
                body = (
                    f'<div class="card"><p>{html.escape(application.definition.description)}</p>'
                    '<p class="muted">Local browser interface. Data stays in the '
                    "configured SQLite database and attachment directory.</p></div>"
                    f"{cards}"
                )
                self._send(HTTPStatus.OK, _page(application, "Home", body))
                return
            if parts[0] != "entity" or len(parts) < 2:
                self._error(HTTPStatus.NOT_FOUND, "Unknown page")
                return
            entity = self._entity(parts[1])
            if len(parts) == 2:
                query = parse_qs(parsed.query).get("q", [""])[0]
                records = application.repository(entity.name).list(
                    search=query or None, limit=200
                )
                headers = "".join(
                    f"<th>{html.escape(field.label or field.name)}</th>"
                    for field in entity.fields
                    if field.field_type != "computed_field"
                )
                rows = []
                for record in records:
                    cells = "".join(
                        f"<td>{_escape(_display_value(application, entity, field, record.get(field.name)))}</td>"
                        for field in entity.fields
                        if field.field_type != "computed_field"
                    )
                    rows.append(
                        f"<tr><td>{record['_id']}</td>{cells}<td>"
                        f'<a href="/entity/{quote(entity.name)}/{record["_id"]}/edit">Edit</a>'
                        "</td></tr>"
                    )
                body = (
                    f'<div class="actions"><h2 style="flex:1">{html.escape(entity.label)}</h2>'
                    f'<a class="button" href="/entity/{quote(entity.name)}/new">New</a></div>'
                    f'<form class="search" method="get" action="/entity/{quote(entity.name)}">'
                    f'<input name="q" value="{html.escape(query, quote=True)}" placeholder="Search">'
                    '<button type="submit">Search</button>'
                    f'<a class="button secondary" href="/entity/{quote(entity.name)}">Clear</a></form>'
                    f'<p class="muted">Returned {len(records)} records. Browser UI currently '
                    "displays up to 200 per page.</p><div class=\"table-wrap\"><table>"
                    f"<thead><tr><th>ID</th>{headers}<th>Actions</th></tr></thead>"
                    f"""<tbody>{''.join(rows) or '<tr><td colspan="99">No records found.</td></tr>'}</tbody>"""
                    "</table></div>"
                )
                self._send(HTTPStatus.OK, _page(application, entity.label, body))
                return
            if len(parts) == 3 and parts[2] == "new":
                fields = "".join(
                    _field_input(
                        application,
                        entity,
                        field
                    )
                    for field in entity.fields
                )
                body = (
                    f'<div class="card"><h2>New {html.escape(entity.label)}</h2>'
                    f'<form method="post" enctype="multipart/form-data" '
                    f'action="/entity/{quote(entity.name)}/create">{_csrf_input(csrf_token)}'
                    f"{fields}{_general_attachment_controls(application)}"
                    '<div class="actions"><button type="submit">Create</button>'
                    f'<a class="button secondary" href="/entity/{quote(entity.name)}">Cancel</a>'
                    "</div></form></div>"
                )
                self._send(
                    HTTPStatus.OK, _page(application, f"New {entity.label}", body)
                )
                return
            if len(parts) == 4 and parts[3] == "edit":
                record_id = int(parts[2])
                record = application.repository(entity.name).get(record_id)
                fields = "".join(
                    _field_input(
                        application,
                        entity,
                        field,
                        record.get(field.name),
                        record_id=record_id
                    )
                    for field in entity.fields
                )
                body = (
                    f'<div class="card"><h2>Edit {html.escape(entity.label)} #{record_id}</h2>'
                    f'<form method="post" enctype="multipart/form-data" '
                    f'action="/entity/{quote(entity.name)}/{record_id}/update">'
                    f"{_csrf_input(csrf_token)}{fields}{_general_attachment_controls(application)}"
                    '<div class="actions"><button type="submit">Save</button>'
                    f'<a class="button secondary" href="/entity/{quote(entity.name)}">Cancel</a>'
                    "</div></form><hr>"
                    f'<form method="post" action="/entity/{quote(entity.name)}/{record_id}/delete" '
                    f'onsubmit="return confirm(\'Delete this record and its attachments?\')">'
                    f"{_csrf_input(csrf_token)}"
                    '<button class="danger" type="submit">Delete record</button></form></div>'
                    f"{_attachment_list(application, entity, record_id, csrf_token)}"
                )
                self._send(
                    HTTPStatus.OK, _page(application, f"Edit {entity.label}", body)
                )
                return
            self._error(HTTPStatus.NOT_FOUND, "Unknown page")

        def do_POST(self) -> None:  # noqa: N802
            try:
                self._validate_request_context(state_changing=True)
                self._post()
            except WebSecurityError as exc:
                self._error(HTTPStatus.FORBIDDEN, str(exc))
            except (
                UnknownEntityError,
                RecordNotFoundError,
                AttachmentNotFoundError,
            ) as exc:
                self._error(HTTPStatus.NOT_FOUND, str(exc))
            except RelationshipDeleteRestrictedError as exc:
                self._error(HTTPStatus.CONFLICT, str(exc))
            except (
                ValidationError,
                RepositoryError,
                AttachmentError,
                WebUIError,
            ) as exc:
                self._error(HTTPStatus.BAD_REQUEST, str(exc))
            except Exception as exc:  # noqa: BLE001
                self._error(HTTPStatus.INTERNAL_SERVER_ERROR, str(exc))

        def _post(self) -> None:
            parsed = urlparse(self.path)
            parts = [part for part in parsed.path.split("/") if part]
            if len(parts) < 3 or parts[0] != "entity":
                self._error(HTTPStatus.NOT_FOUND, "Unknown action")
                return
            entity = self._entity(parts[1])
            raw_length = self.headers.get("Content-Length")
            if raw_length is None:
                raise WebUIError("Content-Length is required")
            try:
                length = int(raw_length)
            except ValueError as exc:
                raise WebUIError("Content-Length must be an integer") from exc
            if length > WEB_MAX_REQUEST_BYTES:
                self._error(
                    HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                    f"Form body exceeds browser limit of {WEB_MAX_REQUEST_BYTES} bytes",
                )
                return

            values, uploads = _parse_request_form(
                self.rfile,
                length,
                self.headers.get("Content-Type", ""),
            )
            try:
                supplied_token = values.pop("_csrf", [""])[0]
                if not secrets.compare_digest(supplied_token, csrf_token):
                    raise WebSecurityError(
                        "CSRF_TOKEN_REJECTED: reload the form and submit again"
                    )
                repository = application.repository(entity.name)
                if len(parts) == 3 and parts[2] == "create":
                    field_uploads = {
                        name: items[0]
                        for name, items in uploads.items()
                        if name != "_general_attachments" and items
                    }
                    application.create_with_attachments(
                        entity.name,
                        _payload_from_form(entity, values),
                        field_uploads=field_uploads,
                        general_uploads=uploads.get("_general_attachments", []),
                    )
                    self._redirect(f"/entity/{quote(entity.name)}")
                    return
                if len(parts) == 4 and parts[3] == "update":
                    record_id = int(parts[2])
                    field_uploads = {
                        name: items[0]
                        for name, items in uploads.items()
                        if name != "_general_attachments" and items
                    }
                    application.update_with_attachments(
                        entity.name,
                        record_id,
                        _payload_from_form(entity, values),
                        field_uploads=field_uploads,
                        general_uploads=uploads.get("_general_attachments", []),
                    )
                    self._redirect(
                        f"/entity/{quote(entity.name)}/{record_id}/edit"
                    )
                    return
                if len(parts) == 4 and parts[3] == "delete":
                    record_id = int(parts[2])
                    repository.delete(record_id)
                    self._redirect(f"/entity/{quote(entity.name)}")
                    return
                if (
                    len(parts) == 6
                    and parts[3] == "attachment"
                    and parts[5] == "delete"
                ):
                    record_id = int(parts[2])
                    attachment_id = int(parts[4])
                    metadata = application.attachments.get(attachment_id)
                    if (
                        metadata["entity"] != entity.name
                        or metadata["record_id"] != record_id
                    ):
                        raise AttachmentPolicyError(
                            "ATTACHMENT_RECORD_LINK_MISMATCH"
                        )
                    application.attachments.delete(attachment_id)
                    self._redirect(
                        f"/entity/{quote(entity.name)}/{record_id}/edit"
                    )
                    return
                self._error(HTTPStatus.NOT_FOUND, "Unknown action")
            finally:
                _close_uploads(uploads)

    return Handler


def create_server(
    application: GenericApplication,
    host: str = "127.0.0.1",
    port: int = 8000,
    *,
    allow_remote: bool = False,
) -> ThreadingHTTPServer:
    application.initialize()
    if port < 0 or port > 65535:
        raise WebUIError("port must be between 0 and 65535")
    if not _is_loopback_host(host) and not allow_remote:
        raise WebUIError(
            "non-loopback binding is disabled; pass allow_remote=True only after "
            "reviewing the no-authentication risk"
        )
    token = secrets.token_urlsafe(32)
    return ThreadingHTTPServer(
        (host, port),
        _handler_class(
            application,
            csrf_token=token,
        ),
    )


def run_web_ui(
    application: GenericApplication,
    host: str = "127.0.0.1",
    port: int = 8000,
    *,
    open_browser: bool = False,
    allow_remote: bool = False,
) -> None:
    server = create_server(
        application,
        host,
        port,
        allow_remote=allow_remote,
    )
    actual_host, actual_port = server.server_address[:2]
    display_host = (
        "127.0.0.1" if actual_host in {"0.0.0.0", "::"} else actual_host
    )
    url = f"http://{display_host}:{actual_port}/"
    print(f"WEB INTERFACE: {url}")
    print("Press Ctrl+C to stop.")
    if allow_remote:
        print(
            "DANGER: Remote binding is enabled. This development server has no "
            "authentication or user permissions."
        )
    if open_browser:
        threading.Timer(0.25, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    finally:
        server.server_close()
