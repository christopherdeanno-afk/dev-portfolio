import { Router } from "express";
import { createRecord, listRecords, updateStatus } from "./service.js";

const router = Router();

router.get("/health", (_req, res) => {
  res.json({ ok: true, module: "account-deletion" });
});

router.get("/api/compliance/account-deletion/records", (_req, res) => {
  res.json({ records: listRecords() });
});

router.post("/api/compliance/account-deletion/records", (req, res) => {
  const actorId = String(req.body?.actorId ?? "").trim();
  if (!actorId) {
    res.status(400).json({ error: "actorId is required" });
    return;
  }

  const created = createRecord({
    actorId,
    targetId: req.body?.targetId ? String(req.body.targetId) : undefined,
    payload: (req.body?.payload ?? {}) as Record<string, unknown>
  });

  res.status(201).json(created);
});

router.patch("/api/compliance/account-deletion/records/:id/status", (req, res) => {
  const status = String(req.body?.status ?? "");
  if (!["open", "in_review", "resolved", "rejected"].includes(status)) {
    res.status(400).json({ error: "invalid status" });
    return;
  }

  const updated = updateStatus(req.params.id, status as "open" | "in_review" | "resolved" | "rejected");
  if (!updated) {
    res.status(404).json({ error: "record not found" });
    return;
  }

  res.json(updated);
});

export default router;
