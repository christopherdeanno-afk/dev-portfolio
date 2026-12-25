import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import pino from 'pino';
import { loadConfig, loadOpenAIKey } from './config/config.js';
import { appFiles, xdgPaths } from './config/xdg.js';
import { buildApp } from './http/app.js';
import { AppState } from './http/state.js';

async function main(): Promise<void> {
  const config = await loadConfig();
  const files = appFiles(xdgPaths());
  await fs.mkdir(files.logsDir, { recursive: true });

  const log = pino(
    {
      level: process.env['INKWELL_LOG_LEVEL'] ?? 'info',
      redact: { paths: ['req.headers.authorization', 'apiKey', 'key', 'OPENAI_API_KEY'], censor: '[redacted]' },
    },
    pino.multistream([
      { stream: pino.destination({ dest: path.join(files.logsDir, 'inkwell.log'), mkdir: true, sync: false }) },
      { stream: process.stdout },
    ]),
  );

  const { key, warning } = await loadOpenAIKey();
  if (warning) log.warn(warning);
  if (!key) log.warn(`No OpenAI API key found. Put OPENAI_API_KEY=... in ${files.secretsFile} (chmod 600) to enable AI features.`);

  const state = new AppState(config, log);
  await state.init();

  const here = path.dirname(fileURLToPath(import.meta.url));
  const webDist = path.resolve(here, '../../web/dist');
  const devOrigins = process.env['INKWELL_DEV'] ? ['http://localhost:5173', 'http://127.0.0.1:5173'] : [];

  const app = await buildApp({ state, log, webDist, allowedOrigins: devOrigins });
  const port = Number(process.env['INKWELL_PORT'] ?? config.server.port);
  await app.listen({ port, host: '127.0.0.1' });
  const url = `http://127.0.0.1:${port}`;
  log.info({ url }, 'Inkwell is running');

  if (config.server.openBrowser && !process.env['INKWELL_DEV'] && !process.env['INKWELL_NO_BROWSER']) {
    try {
      const open = (await import('open')).default;
      await open(url);
    } catch {
      /* headless */
    }
  }

  const shutdown = async (signal: string) => {
    log.info({ signal }, 'shutting down');
    try {
      await state.closeProject();
      await state.mcp.stop();
      await app.close();
    } finally {
      process.exit(0);
    }
  };
  process.on('SIGINT', () => void shutdown('SIGINT'));
  process.on('SIGTERM', () => void shutdown('SIGTERM'));
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
