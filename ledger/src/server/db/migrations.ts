import type Database from 'better-sqlite3';

/**
 * Forward-only, append-only schema migrations. NEVER edit a migration that has shipped;
 * add a new one. Each migration runs inside a transaction together with its bookkeeping row.
 */
export interface Migration {
  id: number;
  name: string;
  up: (db: Database.Database) => void;
}

/** Columns shared by every raw observation table (provenance + time semantics + soft delete). */
const OBS = `
  id TEXT PRIMARY KEY,
  observed_at TEXT NOT NULL,
  local_date TEXT NOT NULL,
  tz TEXT NOT NULL,
  time_precision TEXT NOT NULL DEFAULT 'exact' CHECK (time_precision IN ('exact','approximate','day')),
  source_type TEXT NOT NULL,
  evidence_level INTEGER NOT NULL,
  source_ref TEXT,
  certainty TEXT NOT NULL DEFAULT 'known' CHECK (certainty IN ('known','inferred','ambiguous')),
  raw_input_id TEXT REFERENCES raw_input(id),
  note TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  deleted_at TEXT`;

const obsIndexes = (t: string) => `
  CREATE INDEX ${t}_local_date ON ${t}(local_date) WHERE deleted_at IS NULL;
  CREATE INDEX ${t}_observed_at ON ${t}(observed_at);`;

export const MIGRATIONS: Migration[] = [
  {
    id: 1,
    name: 'foundation',
    up: (db) =>
      db.exec(`
CREATE TABLE setting (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL,
  updated_at TEXT NOT NULL
) STRICT;

-- Single-row table read by audit triggers to attribute writes to an actor.
CREATE TABLE audit_context (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  actor TEXT NOT NULL,
  request_id TEXT,
  reason TEXT
) STRICT;
INSERT INTO audit_context (id, actor) VALUES (1, 'unknown');

CREATE TABLE audit_event (
  seq INTEGER PRIMARY KEY AUTOINCREMENT,
  at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  actor TEXT NOT NULL,
  request_id TEXT,
  reason TEXT,
  action TEXT NOT NULL CHECK (action IN ('insert','update','delete')),
  entity TEXT NOT NULL,
  entity_id TEXT,
  before TEXT,
  after TEXT
) STRICT;
CREATE INDEX audit_event_entity ON audit_event(entity, entity_id);

-- Verbatim text the user typed (quick log / ask). Immutable. Observations link back to it.
CREATE TABLE raw_input (
  id TEXT PRIMARY KEY,
  received_at TEXT NOT NULL,
  local_date TEXT NOT NULL,
  tz TEXT NOT NULL,
  channel TEXT NOT NULL,
  text TEXT NOT NULL,
  interpretation TEXT,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','applied','partially_applied','discarded','answered')),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
) STRICT;
CREATE INDEX raw_input_local_date ON raw_input(local_date);
CREATE TRIGGER raw_input_text_immutable BEFORE UPDATE OF text, received_at ON raw_input
BEGIN SELECT RAISE(ABORT, 'raw_input text is immutable'); END;

-- Content-addressed original files (lab reports, research docs, conversation exports).
CREATE TABLE blob (
  sha256 TEXT PRIMARY KEY,
  size INTEGER NOT NULL,
  mime TEXT,
  original_name TEXT,
  rel_path TEXT NOT NULL,
  created_at TEXT NOT NULL
) STRICT;

CREATE TABLE import_batch (
  id TEXT PRIMARY KEY,
  kind TEXT NOT NULL,
  dataset TEXT,
  source TEXT,
  started_at TEXT NOT NULL,
  finished_at TEXT,
  status TEXT NOT NULL,
  stats TEXT
) STRICT;

-- WEIGHT --------------------------------------------------------------------------------
CREATE TABLE weight_observation (${OBS},
  value REAL NOT NULL CHECK (value > 0),
  unit TEXT NOT NULL CHECK (unit IN ('lb','kg')),
  weight_kg REAL NOT NULL CHECK (weight_kg > 0),
  context TEXT NOT NULL DEFAULT 'other' CHECK (context IN ('am','pm','other')),
  scale TEXT
) STRICT;
${obsIndexes('weight_observation')}

-- FOODS ---------------------------------------------------------------------------------
CREATE TABLE nutrient (
  id INTEGER PRIMARY KEY,
  number TEXT,
  name TEXT NOT NULL,
  unit TEXT NOT NULL,
  rank INTEGER
) STRICT;

CREATE TABLE food (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  brand TEXT,
  category TEXT,
  origin TEXT NOT NULL CHECK (origin IN ('usda','custom','label')),
  dataset TEXT,
  external_id TEXT,
  current_revision_id TEXT,
  archived_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
) STRICT;
CREATE UNIQUE INDEX food_external ON food(dataset, external_id) WHERE external_id IS NOT NULL;

-- Nutrient values are versioned: edits create a new revision; meal items pin the revision used.
CREATE TABLE food_revision (
  id TEXT PRIMARY KEY,
  food_id TEXT NOT NULL REFERENCES food(id),
  revision INTEGER NOT NULL,
  reason TEXT,
  source_type TEXT NOT NULL,
  source_ref TEXT,
  energy_kcal REAL,
  energy_method TEXT,
  protein_g REAL,
  fat_g REAL,
  carb_g REAL,
  fiber_g REAL,
  sugars_g REAL,
  sat_fat_g REAL,
  cholesterol_mg REAL,
  sodium_mg REAL,
  potassium_mg REAL,
  created_at TEXT NOT NULL,
  UNIQUE (food_id, revision)
) STRICT;

CREATE TABLE food_nutrient (
  revision_id TEXT NOT NULL REFERENCES food_revision(id),
  nutrient_id INTEGER NOT NULL REFERENCES nutrient(id),
  amount REAL NOT NULL,
  derivation TEXT,
  PRIMARY KEY (revision_id, nutrient_id)
) STRICT, WITHOUT ROWID;

CREATE TABLE food_portion (
  id TEXT PRIMARY KEY,
  food_id TEXT NOT NULL REFERENCES food(id),
  label TEXT NOT NULL,
  amount REAL NOT NULL DEFAULT 1,
  unit TEXT,
  gram_weight REAL NOT NULL CHECK (gram_weight > 0),
  source TEXT NOT NULL,
  seq INTEGER NOT NULL DEFAULT 0,
  archived_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
) STRICT;
CREATE INDEX food_portion_food ON food_portion(food_id);

CREATE TABLE meal_template (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  note TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  archived_at TEXT
) STRICT;

CREATE TABLE meal_template_item (
  id TEXT PRIMARY KEY,
  template_id TEXT NOT NULL REFERENCES meal_template(id),
  seq INTEGER NOT NULL,
  food_id TEXT NOT NULL REFERENCES food(id),
  quantity REAL NOT NULL,
  unit TEXT NOT NULL,
  portion_id TEXT REFERENCES food_portion(id),
  grams REAL NOT NULL,
  preparation TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
) STRICT;
CREATE INDEX meal_template_item_template ON meal_template_item(template_id);

-- Confirmed phrases -> food or template. Deterministic lookup once confirmed.
CREATE TABLE food_alias (
  id TEXT PRIMARY KEY,
  phrase TEXT NOT NULL,
  phrase_norm TEXT NOT NULL,
  target_kind TEXT NOT NULL CHECK (target_kind IN ('food','template')),
  food_id TEXT REFERENCES food(id),
  template_id TEXT REFERENCES meal_template(id),
  default_quantity REAL,
  default_unit TEXT,
  portion_id TEXT REFERENCES food_portion(id),
  confirmed INTEGER NOT NULL DEFAULT 1,
  use_count INTEGER NOT NULL DEFAULT 0,
  last_used_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  deleted_at TEXT,
  CHECK ((target_kind = 'food' AND food_id IS NOT NULL) OR (target_kind = 'template' AND template_id IS NOT NULL))
) STRICT;
CREATE UNIQUE INDEX food_alias_phrase ON food_alias(phrase_norm) WHERE deleted_at IS NULL;

-- MEALS ---------------------------------------------------------------------------------
CREATE TABLE meal (${OBS},
  name TEXT,
  slot TEXT CHECK (slot IN ('breakfast','lunch','dinner','snack')),
  template_id TEXT REFERENCES meal_template(id)
) STRICT;
${obsIndexes('meal')}

CREATE TABLE meal_item (
  id TEXT PRIMARY KEY,
  meal_id TEXT NOT NULL REFERENCES meal(id),
  seq INTEGER NOT NULL,
  food_id TEXT NOT NULL REFERENCES food(id),
  food_revision_id TEXT NOT NULL REFERENCES food_revision(id),
  quantity REAL NOT NULL CHECK (quantity >= 0),
  unit TEXT NOT NULL,
  portion_id TEXT REFERENCES food_portion(id),
  grams REAL NOT NULL CHECK (grams >= 0),
  preparation TEXT,
  certainty TEXT NOT NULL DEFAULT 'known' CHECK (certainty IN ('known','inferred','ambiguous')),
  input_text TEXT,
  note TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  deleted_at TEXT
) STRICT;
CREATE INDEX meal_item_meal ON meal_item(meal_id);
CREATE INDEX meal_item_food ON meal_item(food_id);

-- DAY-LEVEL USER ASSERTIONS: logging completeness and adherence label --------------------
CREATE TABLE day_record (
  local_date TEXT PRIMARY KEY,
  food_log_status TEXT NOT NULL DEFAULT 'unknown' CHECK (food_log_status IN ('unknown','partial','complete')),
  adherence TEXT NOT NULL DEFAULT 'unknown' CHECK (adherence IN ('unknown','on_plan','minor_deviation','off_plan')),
  note TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
) STRICT;

CREATE TABLE deviation (${OBS},
  reasons TEXT NOT NULL DEFAULT '[]',
  description TEXT,
  meal_id TEXT REFERENCES meal(id)
) STRICT;
${obsIndexes('deviation')}

CREATE TABLE diet_phase_type (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  description TEXT,
  sort INTEGER NOT NULL DEFAULT 0,
  builtin INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  archived_at TEXT
) STRICT;

CREATE TABLE diet_phase (
  id TEXT PRIMARY KEY,
  phase_type_id TEXT NOT NULL REFERENCES diet_phase_type(id),
  start_date TEXT NOT NULL,
  end_date TEXT,
  label_source TEXT NOT NULL DEFAULT 'user' CHECK (label_source IN ('user','derived')),
  source_type TEXT NOT NULL,
  evidence_level INTEGER NOT NULL,
  source_ref TEXT,
  note TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  deleted_at TEXT,
  CHECK (end_date IS NULL OR end_date >= start_date)
) STRICT;
CREATE INDEX diet_phase_dates ON diet_phase(start_date, end_date) WHERE deleted_at IS NULL;

-- SYMPTOMS ------------------------------------------------------------------------------
CREATE TABLE symptom_type (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  category TEXT NOT NULL DEFAULT 'general',
  aliases TEXT NOT NULL DEFAULT '[]',
  has_location INTEGER NOT NULL DEFAULT 0,
  pinned INTEGER NOT NULL DEFAULT 0,
  sort INTEGER NOT NULL DEFAULT 0,
  builtin INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  archived_at TEXT
) STRICT;

CREATE TABLE symptom_observation (${OBS},
  symptom_type_id TEXT NOT NULL REFERENCES symptom_type(id),
  present INTEGER NOT NULL CHECK (present IN (0,1)),
  severity REAL CHECK (severity IS NULL OR (severity >= 0 AND severity <= 10)),
  location TEXT,
  duration_minutes REAL,
  onset_at TEXT,
  ended_at TEXT
) STRICT;
${obsIndexes('symptom_observation')}
CREATE INDEX symptom_observation_type ON symptom_observation(symptom_type_id, local_date);

CREATE TABLE bowel_movement (${OBS},
  bristol INTEGER CHECK (bristol IS NULL OR bristol BETWEEN 1 AND 7),
  straining INTEGER CHECK (straining IN (0,1)),
  incomplete INTEGER CHECK (incomplete IN (0,1)),
  pain REAL CHECK (pain IS NULL OR (pain >= 0 AND pain <= 10)),
  blood TEXT CHECK (blood IN ('none','trace','visible')),
  urgency INTEGER CHECK (urgency IN (0,1))
) STRICT;
${obsIndexes('bowel_movement')}

-- ACTIVITY / CONTEXT --------------------------------------------------------------------
CREATE TABLE activity_observation (${OBS},
  metric TEXT NOT NULL,
  value REAL NOT NULL CHECK (value >= 0),
  unit TEXT NOT NULL,
  period TEXT NOT NULL DEFAULT 'day_total' CHECK (period IN ('day_total','session')),
  device TEXT
) STRICT;
${obsIndexes('activity_observation')}
CREATE INDEX activity_observation_metric ON activity_observation(metric, local_date);

CREATE TABLE context_observation (${OBS},
  kind TEXT NOT NULL,
  value_num REAL,
  value_text TEXT
) STRICT;
${obsIndexes('context_observation')}
CREATE INDEX context_observation_kind ON context_observation(kind, local_date);

CREATE TABLE note (${OBS},
  text TEXT NOT NULL,
  tags TEXT NOT NULL DEFAULT '[]'
) STRICT;
${obsIndexes('note')}

-- LABS / MEDICATIONS --------------------------------------------------------------------
CREATE TABLE lab_report (${OBS},
  provider TEXT,
  lab_name TEXT,
  reported_at TEXT,
  blob_sha256 TEXT REFERENCES blob(sha256)
) STRICT;
${obsIndexes('lab_report')}

CREATE TABLE lab_result (${OBS},
  report_id TEXT REFERENCES lab_report(id),
  test_name TEXT NOT NULL,
  test_code TEXT,
  value_num REAL,
  value_text TEXT,
  unit TEXT,
  ref_low REAL,
  ref_high REAL,
  ref_text TEXT,
  flag TEXT,
  CHECK (value_num IS NOT NULL OR value_text IS NOT NULL)
) STRICT;
${obsIndexes('lab_result')}
CREATE INDEX lab_result_test ON lab_result(test_name, local_date);

CREATE TABLE medication (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  kind TEXT NOT NULL DEFAULT 'medication' CHECK (kind IN ('medication','supplement')),
  note TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  deleted_at TEXT
) STRICT;

CREATE TABLE medication_event (${OBS},
  medication_id TEXT NOT NULL REFERENCES medication(id),
  event TEXT NOT NULL CHECK (event IN ('start','change','stop','dose')),
  amount REAL,
  unit TEXT,
  frequency TEXT
) STRICT;
${obsIndexes('medication_event')}

-- DERIVED (disposable, reproducible) ------------------------------------------------------
CREATE TABLE derived_result (
  id TEXT PRIMARY KEY,
  method_id TEXT NOT NULL,
  method_version TEXT NOT NULL,
  params TEXT NOT NULL DEFAULT '{}',
  window_start TEXT,
  window_end TEXT,
  inputs TEXT NOT NULL DEFAULT '{}',
  output TEXT NOT NULL,
  computed_at TEXT NOT NULL
) STRICT;
CREATE INDEX derived_result_method ON derived_result(method_id, computed_at);

-- PAIRED DEVICES (phone access) -----------------------------------------------------------
CREATE TABLE device (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  token_hash TEXT NOT NULL UNIQUE,
  created_at TEXT NOT NULL,
  last_seen_at TEXT,
  revoked_at TEXT
) STRICT;

-- LEXICAL INDEXES (derived; rebuildable) --------------------------------------------------
CREATE VIRTUAL TABLE food_fts USING fts5(food_id UNINDEXED, name, aliases, tokenize = 'porter unicode61 remove_diacritics 2');
CREATE VIRTUAL TABLE text_fts USING fts5(entity UNINDEXED, entity_id UNINDEXED, local_date UNINDEXED, body, tokenize = 'porter unicode61 remove_diacritics 2');
`),
  },
  {
    id: 2,
    name: 'builtin_symptoms_and_phases',
    up: (db) => {
      const now = new Date().toISOString();
      const sym = db.prepare(`INSERT INTO symptom_type (id, name, category, aliases, has_location, pinned, sort, builtin, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)`);
      const symptoms: [string, string, string, string[], number, number][] = [
        ['fatigue', 'Tiredness', 'energy', ['tired', 'tiredness', 'fatigue', 'fatigued', 'exhausted', 'worn out', 'low energy', 'sleepy', 'drained'], 0, 1],
        ['bloating', 'Bloating', 'digestive', ['bloated', 'bloating', 'gassy', 'distended'], 0, 1],
        ['constipation', 'Constipation', 'digestive', ['constipated', 'constipation', 'backed up', 'cant go', "can't go", "haven't shit", 'havent shit', "haven't pooped", 'havent pooped', "haven't gone"], 0, 1],
        ['gout', 'Gout', 'joint', ['gout', 'gout flare', 'gout attack', 'podagra'], 1, 1],
        ['seborrheic_dermatitis', 'Seborrheic dermatitis', 'skin', ['dermatitis', 'seb derm', 'seborrheic dermatitis', 'seborrheic', 'dandruff', 'flaky skin'], 1, 1],
        ['hemorrhoids', 'Hemorrhoids', 'digestive', ['hemorrhoids', 'hemorrhoid', 'haemorrhoids', 'piles', 'roids'], 0, 1],
        ['diarrhea', 'Diarrhea', 'digestive', ['diarrhea', 'diarrhoea', 'the runs', 'loose stool', 'loose stools'], 0, 0],
        ['reflux', 'Reflux / heartburn', 'digestive', ['reflux', 'heartburn', 'acid reflux', 'gerd'], 0, 0],
        ['abdominal_discomfort', 'Abdominal discomfort', 'digestive', ['stomach ache', 'stomachache', 'abdominal pain', 'cramps', 'cramping', 'stomach pain', 'gut pain'], 0, 0],
        ['hunger', 'Hunger', 'appetite', ['hungry', 'hunger', 'starving'], 0, 0],
        ['cravings', 'Cravings', 'appetite', ['craving', 'cravings', 'craving sugar', 'craving carbs'], 0, 0],
      ];
      symptoms.forEach(([id, name, cat, aliases, loc, pinned], i) =>
        sym.run(id, name, cat, JSON.stringify(aliases), loc, pinned, i, now, now));
      const ph = db.prepare(`INSERT INTO diet_phase_type (id, name, description, sort, builtin, created_at, updated_at) VALUES (?, ?, ?, ?, 1, ?, ?)`);
      const phases: [string, string][] = [
        ['strict_carnivore', 'Strict carnivore'],
        ['mostly_carnivore', 'Mostly carnivore'],
        ['mixed', 'Mixed diet'],
        ['fasting', 'Fasting'],
      ];
      phases.forEach(([id, name], i) =>
        ph.run(id, name, 'User-labelled phase. Criteria are defined by the user (and later the research corpus), not by the app.', i, now, now));
    },
  },
  {
    id: 3,
    name: 'api_tokens',
    up: (db) =>
      db.exec(`
-- Bearer tokens for MCP / programmatic clients. Only the SHA-256 of a token is stored.
CREATE TABLE api_token (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  token_hash TEXT NOT NULL UNIQUE,
  scope TEXT NOT NULL CHECK (scope IN ('read','write')),
  created_at TEXT NOT NULL,
  last_used_at TEXT,
  revoked_at TEXT
) STRICT;`),
  },
  {
    id: 4,
    name: 'research_corpus_and_plan',
    up: (db) =>
      db.exec(`
-- The user's research documents. Originals live in blob (byte-exact). Each re-import of changed
-- content creates a new version; old versions are kept.
CREATE TABLE research_document (
  id TEXT PRIMARY KEY,
  doc_key TEXT NOT NULL,
  version INTEGER NOT NULL,
  title TEXT NOT NULL,
  filename TEXT,
  role TEXT NOT NULL DEFAULT 'core' CHECK (role IN ('foundational','core','context')),
  blob_sha256 TEXT NOT NULL REFERENCES blob(sha256),
  text_sha256 TEXT NOT NULL,
  char_count INTEGER NOT NULL,
  source_type TEXT NOT NULL DEFAULT 'source_document',
  note TEXT,
  imported_at TEXT NOT NULL,
  superseded_at TEXT,
  archived_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  UNIQUE (doc_key, version)
) STRICT;

-- Derived, rebuildable: chunks of the original text with exact character offsets.
CREATE TABLE research_chunk (
  id TEXT PRIMARY KEY,
  document_id TEXT NOT NULL REFERENCES research_document(id),
  seq INTEGER NOT NULL,
  heading_path TEXT NOT NULL,
  char_start INTEGER NOT NULL,
  char_end INTEGER NOT NULL,
  text TEXT NOT NULL,
  clean_text TEXT NOT NULL,
  chunker_version TEXT NOT NULL
) STRICT;
CREATE INDEX research_chunk_doc ON research_chunk(document_id, seq);
CREATE VIRTUAL TABLE research_fts USING fts5(chunk_id UNINDEXED, heading, body, tokenize = 'porter unicode61 remove_diacritics 2');

-- User decisions about how a specific food counts against the plan (raw user data).
CREATE TABLE food_plan_override (
  food_id TEXT PRIMARY KEY REFERENCES food(id),
  plan_status TEXT NOT NULL CHECK (plan_status IN ('on_plan','off_plan')),
  note TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
) STRICT;`),
  },
];

/** Tables whose user-facing rows get full insert/update/delete audit. */
export const AUDITED_FULL = [
  'setting', 'raw_input', 'weight_observation', 'meal', 'meal_item', 'meal_template', 'meal_template_item',
  'food_alias', 'day_record', 'deviation', 'diet_phase_type', 'diet_phase', 'symptom_type',
  'symptom_observation', 'bowel_movement', 'activity_observation', 'context_observation', 'note',
  'lab_report', 'lab_result', 'medication', 'medication_event', 'device', 'blob', 'api_token',
  'research_document', 'food_plan_override',
];
/** Catalog tables bulk-loaded by importers: inserts are tracked via import_batch; edits audited. */
export const AUDITED_CHANGES_ONLY = ['food', 'food_revision', 'food_portion'];

/** Tables that feed text_fts, with the SQL expression producing the indexed body. */
export const TEXT_INDEXED: Record<string, string> = {
  note: `NEW.text`,
  raw_input: `NEW.text`,
  meal: `coalesce(NEW.name,'') || ' ' || coalesce(NEW.note,'')`,
  symptom_observation: `NEW.note`,
  bowel_movement: `NEW.note`,
  deviation: `coalesce(NEW.description,'') || ' ' || coalesce(NEW.note,'')`,
  weight_observation: `NEW.note`,
  activity_observation: `NEW.note`,
  context_observation: `coalesce(NEW.value_text,'') || ' ' || coalesce(NEW.note,'')`,
  lab_result: `NEW.test_name || ' ' || coalesce(NEW.value_text,'') || ' ' || coalesce(NEW.note,'')`,
  medication_event: `NEW.note`,
};
