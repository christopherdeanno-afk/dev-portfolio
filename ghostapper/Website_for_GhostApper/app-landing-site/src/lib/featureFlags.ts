import { loadSiteConfig } from './config';

export function isFuturePageEnabled(key: string): boolean {
  const config = loadSiteConfig();
  return Boolean(config.futurePages?.[key]?.enabled);
}

export function getFuturePageTitle(key: string): string {
  const config = loadSiteConfig();
  return config.futurePages?.[key]?.title ?? 'Reserved Page';
}
