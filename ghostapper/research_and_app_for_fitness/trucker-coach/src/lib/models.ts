import type { ProfileMap } from "@/lib/db";

const DEFAULT_MODEL = process.env.COACH_MODEL ?? "gpt-4.1-mini";
const MODEL_ID_PATTERN = /^[a-zA-Z0-9][a-zA-Z0-9._:-]{1,127}$/;

function sanitizeModelId(input: string | undefined | null): string | null {
  if (!input) {
    return null;
  }
  const trimmed = input.trim();
  if (!trimmed) {
    return null;
  }
  if (!MODEL_ID_PATTERN.test(trimmed)) {
    return null;
  }
  return trimmed;
}

export function resolveActiveModel(profile: ProfileMap): string {
  const fromProfile = sanitizeModelId(profile.active_model);
  if (fromProfile) {
    return fromProfile;
  }
  return DEFAULT_MODEL;
}

export function preferredModelOrder(modelIds: string[]): string[] {
  const preferred = [
    "gpt-5.5",
    "gpt-5.5-pro",
    "gpt-5.4",
    "gpt-5.4-mini",
    "gpt-4.1",
    "gpt-4.1-mini",
  ];

  const presentPreferred = preferred.filter((id) => modelIds.includes(id));
  if (presentPreferred.length > 0) {
    return presentPreferred;
  }

  return modelIds.slice(0, 6);
}

export function filterCoachModels(modelIds: string[]): string[] {
  return modelIds
    .filter((id) => id.startsWith("gpt-") || id.startsWith("o"))
    .filter((id) => !id.includes("realtime"))
    .filter((id) => !id.includes("audio"))
    .filter((id) => !id.includes("transcribe"))
    .filter((id) => !id.includes("tts"))
    .filter((id) => !id.includes("image"))
    .filter((id) => !id.includes("moderation"))
    .sort();
}

export function coerceModelSetting(input: string): string {
  const sanitized = sanitizeModelId(input);
  if (!sanitized) {
    return DEFAULT_MODEL;
  }
  return sanitized;
}

