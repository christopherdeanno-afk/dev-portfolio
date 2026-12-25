/**
 * Provenance vocabulary. Every raw observation row carries `source_type` and `evidence_level`
 * so analytical components can weigh evidence. Lower evidence_level = stronger evidence.
 * The ordering is a default; it is guidance for analysis, not an absolute rule.
 */
export const SOURCE_TYPES = {
  direct_measurement: { level: 1, label: 'Direct measurement (e.g. scale reading entered by user)' },
  structured_entry: { level: 2, label: 'Structured contemporaneous entry' },
  wearable_manual: { level: 2, label: 'Wearable reading transcribed manually (e.g. Apple Watch)' },
  deterministic_parse: { level: 2, label: 'Free text parsed by deterministic rules, confirmed by user' },
  assistant_relayed: { level: 2, label: 'Value the user stated, relayed unchanged by an AI assistant (MCP)' },
  source_document: { level: 3, label: 'Source document / lab report' },
  free_text_note: { level: 4, label: 'Contemporaneous free-text note' },
  historical_self_report: { level: 5, label: 'Historical self-report (recollection, old conversation)' },
  user_confirmed_extraction: { level: 5, label: 'Model extraction confirmed by user' },
  local_model_extraction: { level: 6, label: 'Local model extraction (unconfirmed)' },
  cloud_model_extraction: { level: 6, label: 'Cloud model extraction (unconfirmed)' },
  model_inference: { level: 7, label: 'Model inference' },
} as const;

export type SourceType = keyof typeof SOURCE_TYPES;
export const SOURCE_TYPE_KEYS = Object.keys(SOURCE_TYPES) as SourceType[];
export const evidenceLevel = (s: SourceType) => SOURCE_TYPES[s].level;

/** How certain the system is about the interpretation of an entry (not the truth of the fact). */
export type Certainty = 'known' | 'inferred' | 'ambiguous';

/** Who/what performed a write. Recorded in the audit log for every change. */
export type Actor = 'user' | 'system' | 'importer' | 'local_model' | 'cloud_model' | 'mcp_client' | 'migration';

export interface Provenance {
  source_type: SourceType;
  /** e.g. raw_input id, conversation message id, document sha256, fdc id. JSON object. */
  source_ref?: Record<string, unknown> | null;
  certainty?: Certainty;
}
