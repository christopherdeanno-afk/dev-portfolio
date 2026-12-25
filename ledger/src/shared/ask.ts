/** Wire types for the Ask / quick-log flow, shared by server and web. */
import type { Certainty } from './provenance.ts';

export interface FoodCandidate {
  id: string;
  name: string;
  dataset: string | null;
  origin: string;
  kcal_per_100g: number | null;
}

export interface ItemProposal {
  text: string;
  phrase: string;
  quantity: number;
  quantity_given: boolean;
  unit: string | null;
  portion_id: string | null;
  preparation: string | null;
  food_id: string | null;
  food_name: string | null;
  via: 'alias' | 'history' | 'search' | 'none';
  candidates: FoodCandidate[];
  portions: { id: string; label: string; unit: string | null; gram_weight: number }[];
  grams: number | null;
  kcal: number | null;
  explanation: string | null;
  certainty: Certainty;
  problem: string | null;
  remember: boolean;
}

export type Action =
  | { kind: 'weight'; label: string; certainty: Certainty; data: { value: number; unit: 'lb' | 'kg'; context: 'am' | 'pm' | 'other' } }
  | { kind: 'activity'; label: string; certainty: Certainty; data: { metric: string; value: number } }
  | { kind: 'context'; label: string; certainty: Certainty; data: { kind: string; value_num?: number | null; value_text?: string | null } }
  | { kind: 'symptom'; label: string; certainty: Certainty; data: { symptom_type_id: string; present: boolean; severity: number | null; location: string | null; note?: string | null } }
  | { kind: 'bowel'; label: string; certainty: Certainty; data: { bristol: number | null; straining: boolean | null; blood: 'trace' | 'visible' | null } }
  | { kind: 'day'; label: string; certainty: Certainty; data: { adherence?: string; food_log_status?: string; reasons?: string[] } }
  | { kind: 'meal'; label: string; certainty: Certainty; data: { slot: string | null; template_id: string | null; items: ItemProposal[] } }
  | { kind: 'copy_meals'; label: string; certainty: Certainty; data: { from_date: string; slot: string | null; meal_count: number } }
  | { kind: 'note'; label: string; certainty: Certainty; data: { text: string } };

export interface Proposal {
  text: string;
  date: string;
  date_phrase: string | null;
  mode: 'log' | 'question';
  actions: Action[];
  facts: string[];
  leftover: string;
  suggest_note: boolean;
  answer: Answer | null;
}

export interface Answer {
  /** Which tier answered. Level 0 = deterministic. */
  tier: 0 | 1 | 2;
  handler: string;
  text: string;
  /** Supporting records so the answer can be verified. */
  evidence: { kind: string; id?: string; date?: string; label: string }[];
  caveats: string[];
  table?: { columns: string[]; rows: (string | number | null)[][] };
}
