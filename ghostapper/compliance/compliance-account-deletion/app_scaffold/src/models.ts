export type RecordStatus = "open" | "in_review" | "resolved" | "rejected";

export interface ComplianceRecord {
  id: string;
  module: "account-deletion";
  actorId: string;
  targetId?: string;
  payload: Record<string, unknown>;
  status: RecordStatus;
  createdAt: string;
  updatedAt: string;
}
