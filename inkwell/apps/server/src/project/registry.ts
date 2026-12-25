import fs from 'node:fs/promises';
import path from 'node:path';
import YAML from 'yaml';
import { RegistrySchema, type Registry, type RegistryEntry } from '@inkwell/shared';
import { writeFileAtomic } from '../fs/atomic.js';
import { ProjectModel } from '../model/project.js';

export interface RegistryEntryStatus extends RegistryEntry {
  /** false when the path no longer contains a valid project */
  available: boolean;
}

/** Lightweight list of known projects (doc 06 §2). Not an index; contents of projects are never read here. */
export class ProjectRegistry {
  private data: Registry = { version: 1, projects: [] };

  constructor(readonly file: string) {}

  async load(): Promise<void> {
    try {
      this.data = RegistrySchema.parse(YAML.parse(await fs.readFile(this.file, 'utf8')) ?? {});
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code !== 'ENOENT') throw err;
      this.data = { version: 1, projects: [] };
    }
  }

  private async save(): Promise<void> {
    await fs.mkdir(path.dirname(this.file), { recursive: true });
    await writeFileAtomic(this.file, YAML.stringify(this.data));
  }

  async list(): Promise<RegistryEntryStatus[]> {
    const out: RegistryEntryStatus[] = [];
    for (const p of this.data.projects) out.push({ ...p, available: await ProjectModel.isProject(p.path) });
    return out.sort((a, b) => (b.lastOpened ?? '').localeCompare(a.lastOpened ?? ''));
  }

  get(id: string): RegistryEntry | undefined {
    return this.data.projects.find((p) => p.id === id);
  }

  findByPath(p: string): RegistryEntry | undefined {
    const abs = path.resolve(p);
    return this.data.projects.find((e) => path.resolve(e.path) === abs);
  }

  async upsert(entry: RegistryEntry): Promise<void> {
    const i = this.data.projects.findIndex((p) => p.id === entry.id);
    if (i >= 0) this.data.projects[i] = { ...this.data.projects[i], ...entry };
    else this.data.projects.push(entry);
    await this.save();
  }

  async touch(id: string, patch: Partial<RegistryEntry> = {}): Promise<void> {
    const e = this.get(id);
    if (!e) return;
    Object.assign(e, patch, { lastOpened: new Date().toISOString() });
    await this.save();
  }

  /** Re-point a registered project that was moved externally. Verifies identity by manifest id. */
  async relocate(id: string, newPath: string): Promise<boolean> {
    const e = this.get(id);
    if (!e) return false;
    if (!(await ProjectModel.isProject(newPath))) return false;
    const { ProjectFS } = await import('../fs/projectfs.js');
    const pfs = new ProjectFS(newPath);
    await pfs.init();
    const manifest = await new ProjectModel(pfs).readProjectManifest();
    if (manifest.id !== id) return false;
    e.path = path.resolve(newPath);
    await this.save();
    return true;
  }

  async remove(id: string): Promise<void> {
    this.data.projects = this.data.projects.filter((p) => p.id !== id);
    await this.save();
  }
}
