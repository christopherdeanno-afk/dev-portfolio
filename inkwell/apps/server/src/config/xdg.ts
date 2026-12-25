import os from 'node:os';
import path from 'node:path';

const APP = 'inkwell';

function env(name: string, fallback: string): string {
  const v = process.env[name];
  return v && v.trim() ? v : fallback;
}

export interface XdgPaths {
  config: string;
  data: string;
  cache: string;
  state: string;
}

/** Resolve XDG base directories for this app. Overridable for tests via INKWELL_HOME. */
export function xdgPaths(): XdgPaths {
  const override = process.env['INKWELL_HOME'];
  if (override) {
    return {
      config: path.join(override, 'config'),
      data: path.join(override, 'data'),
      cache: path.join(override, 'cache'),
      state: path.join(override, 'state'),
    };
  }
  const home = os.homedir();
  return {
    config: path.join(env('XDG_CONFIG_HOME', path.join(home, '.config')), APP),
    data: path.join(env('XDG_DATA_HOME', path.join(home, '.local', 'share')), APP),
    cache: path.join(env('XDG_CACHE_HOME', path.join(home, '.cache')), APP),
    state: path.join(env('XDG_STATE_HOME', path.join(home, '.local', 'state')), APP),
  };
}

export const appFiles = (x: XdgPaths = xdgPaths()) => ({
  configFile: path.join(x.config, 'config.yaml'),
  secretsFile: path.join(x.config, 'secrets.env'),
  registryFile: path.join(x.data, 'registry.yaml'),
  backupsDir: path.join(x.data, 'backups'),
  historyDir: path.join(x.data, 'projects'),
  projectCacheDir: (projectId: string) => path.join(x.cache, 'projects', projectId),
  toolsCache: path.join(x.cache, 'tools.json'),
  logsDir: path.join(x.state, 'logs'),
  lockFile: path.join(x.state, 'server.lock'),
});

export function expandHome(p: string): string {
  if (p === '~') return os.homedir();
  if (p.startsWith('~/')) return path.join(os.homedir(), p.slice(2));
  return p;
}
