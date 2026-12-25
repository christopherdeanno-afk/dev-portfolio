const base = "/api/compliance/reviewer-seed-data";
const out = document.getElementById("output");

function show(value) {
  out.textContent = typeof value === "string" ? value : JSON.stringify(value, null, 2);
}

document.getElementById("createBtn").addEventListener("click", async () => {
  try {
    const actorId = document.getElementById("actorId").value.trim();
    const targetId = document.getElementById("targetId").value.trim();
    const payload = JSON.parse(document.getElementById("payload").value || "{}");

    const res = await fetch(base + "/records", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ actorId, targetId: targetId || undefined, payload })
    });

    show(await res.json());
  } catch (error) {
    show(String(error));
  }
});

document.getElementById("listBtn").addEventListener("click", async () => {
  const res = await fetch(base + "/records");
  show(await res.json());
});
