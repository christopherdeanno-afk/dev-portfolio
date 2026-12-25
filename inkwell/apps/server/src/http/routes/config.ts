import type { FastifyPluginAsyncZod } from 'fastify-type-provider-zod';
import { z } from 'zod';
import { ConfigSchema, loadOpenAIKey, saveConfig } from '../../config/config.js';
import { appFiles, xdgPaths } from '../../config/xdg.js';
import type { AppState } from '../state.js';
import { readMcpToken, rotateMcpToken } from '../../mcp/server.js';
import { buildCatalog } from '../../ai/models.js';

export const configRoutes: FastifyPluginAsyncZod = async (app) => {
  const state = (app as unknown as { state: AppState }).state;

  app.get('/config', async () => {
    const { key, warning } = await loadOpenAIKey();
    const files = appFiles(xdgPaths());
    const models = key ? await state.openai.verifyModels() : { missing: [], checked: false };
    return {
      config: state.config,
      openai: { configured: key !== null, warning: warning ?? null, missingModels: models.missing, modelsChecked: models.checked },
      paths: {
        config: files.configFile,
        secrets: files.secretsFile,
        registry: files.registryFile,
        backups: files.backupsDir,
        cache: xdgPaths().cache,
        logs: files.logsDir,
      },
    };
  });

  app.put('/config', { schema: { body: z.record(z.string(), z.unknown()) } }, async (req) => {
    const next = ConfigSchema.parse({ ...state.config, ...req.body });
    state.config = next;
    await saveConfig(next);
    state.openai.reset();
    await state.mcp.start().catch(() => {});
    state.emitEvent('config.changed', {});
    return { config: next };
  });

  /** Models the account can actually use, grouped and annotated for the Settings dropdowns. */
  app.get('/models', async () => {
    const ids = await state.openai.listModelIds();
    return { models: ids ? buildCatalog(ids) : [], live: !!ids };
  });
  app.post('/models/refresh', async () => {
    state.openai.reset();
    const ids = await state.openai.listModelIds();
    return { models: ids ? buildCatalog(ids) : [], live: !!ids };
  });

  app.get('/backups', async () => {
    const b = state.backupScheduler;
    return { backups: b ? await b.list() : [], dir: b?.dir() ?? null };
  });
  app.post('/backups', async () => {
    const b = state.backupScheduler;
    if (!b) throw Object.assign(new Error('No project open'), { statusCode: 409 });
    return { backup: await b.backupNow() };
  });

  app.get('/tools', async () => ({ tools: state.tools.list() }));
  app.post('/tools/rescan', async () => ({ tools: await state.tools.discover() }));

  app.get('/mcp/status', async () => ({ status: state.mcp.status(), hasToken: (await readMcpToken()) !== null }));

  /** Generate or rotate the bearer token. The token is returned once for copying; it is stored only in secrets.env. */
  app.post('/mcp/token', async () => {
    const token = await rotateMcpToken();
    await state.mcp.start().catch(() => {});
    return { token };
  });
};
