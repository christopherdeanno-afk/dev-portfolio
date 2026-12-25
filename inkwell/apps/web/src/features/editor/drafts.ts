/** Crash-recovery drafts in IndexedDB, keyed by project+path. */

export interface Draft {
  key: string;
  path: string;
  projectId: string;
  baseRevision: string;
  text: string;
  ts: number;
}

const DB = 'inkwell-drafts';
const STORE = 'drafts';

function openDb(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB, 1);
    req.onupgradeneeded = () => req.result.createObjectStore(STORE, { keyPath: 'key' });
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

const key = (projectId: string, path: string) => `${projectId}::${path}`;

export async function saveDraft(d: Omit<Draft, 'key'>): Promise<void> {
  const db = await openDb();
  await new Promise<void>((resolve, reject) => {
    const tx = db.transaction(STORE, 'readwrite');
    tx.objectStore(STORE).put({ ...d, key: key(d.projectId, d.path) });
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
  db.close();
}

export async function loadDraft(projectId: string, path: string): Promise<Draft | null> {
  const db = await openDb();
  const r = await new Promise<Draft | null>((resolve, reject) => {
    const req = db.transaction(STORE, 'readonly').objectStore(STORE).get(key(projectId, path));
    req.onsuccess = () => resolve((req.result as Draft | undefined) ?? null);
    req.onerror = () => reject(req.error);
  });
  db.close();
  return r;
}

export async function clearDraft(projectId: string, path: string): Promise<void> {
  const db = await openDb();
  await new Promise<void>((resolve, reject) => {
    const tx = db.transaction(STORE, 'readwrite');
    tx.objectStore(STORE).delete(key(projectId, path));
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
  db.close();
}
