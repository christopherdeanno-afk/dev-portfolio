import { randomUUID } from "node:crypto";
import type { ComplianceRecord, RecordStatus } from "./models.js";

const store = new Map<string, ComplianceRecord>();

export function listRecords(): ComplianceRecord[] {
  return Array.from(store.values()).sort((a, b) => a.createdAt.localeCompare(b.createdAt));
}

export function createRecord(input: {
  actorId: string;
  targetId?: string;
  payload: Record<string, unknown>;
}): ComplianceRecord {
  const now = new Date().toISOString();
  const record: ComplianceRecord = {
    id: randomUUID(),
    module: "reviewer-seed-data",
    actorId: input.actorId,
    targetId: input.targetId,
    payload: input.payload,
    status: "open",
    createdAt: now,
    updatedAt: now
  };

  store.set(record.id, record);
  return record;
}

export function updateStatus(id: string, status: RecordStatus): ComplianceRecord | null {
  const record = store.get(id);
  if (!record) return null;

  const updated: ComplianceRecord = {
    ...record,
    status,
    updatedAt: new Date().toISOString()
  };

  store.set(id, updated);
  return updated;
}
