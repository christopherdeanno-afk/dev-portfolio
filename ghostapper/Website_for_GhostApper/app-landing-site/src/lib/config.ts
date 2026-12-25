import fs from 'node:fs';
import path from 'node:path';
import YAML from 'yaml';

export type NavItem = {
  label: string;
  href: string;
  enabled: boolean;
};

export type FuturePageConfig = {
  enabled: boolean;
  route: string;
  title: string;
};

export type SiteConfig = {
  site: {
    name: string;
    tagline: string;
    description: string;
    ownerName: string;
    contactEmail: string;
    supportEmail: string;
    siteUrl: string;
  };
  hero: {
    eyebrow: string;
    title: string;
    subtitle: string;
    primaryButtonText: string;
    primaryButtonUrl: string;
    secondaryButtonText: string;
    secondaryButtonUrl: string;
  };
  app: {
    title: string;
    body: string;
    bullets: string[];
  };
  about: {
    title: string;
    body: string;
  };
  help: {
    title: string;
    body: string;
    items?: string[];
  };
  launch: {
    title: string;
    body: string;
    items: Array<{ label: string; value: string }>;
  };
  support: {
    responseNote: string;
    contactInstructions: string[];
  };
  ads: {
    status: 'STUB_ONLY' | 'NOT_CONFIGURED' | 'CONFIGURED';
    topBlockOneLabel: string;
    topBlockTwoLabel: string;
    midPageLabel: string;
    disclosure: string;
  };
  links: {
    googlePlay: string;
    privacy: string;
    terms: string;
    support: string;
    contact: string;
  };
  navigation: NavItem[];
  futurePages: Record<string, FuturePageConfig>;
};

export type LegalSection = {
  title: string;
  status: string;
  effectiveDate: string;
  intro: string;
  sections: Array<{ heading: string; body: string }>;
  contractorNote?: string;
};

export type LegalConfig = {
  privacy: LegalSection;
  terms: LegalSection;
  support: LegalSection;
};

function readYamlFile<T>(relativePath: string): T {
  const filePath = path.join(process.cwd(), relativePath);
  const raw = fs.readFileSync(filePath, 'utf8');
  return YAML.parse(raw) as T;
}

export function loadSiteConfig(): SiteConfig {
  return readYamlFile<SiteConfig>(path.join('src', 'content', 'site.yaml'));
}

export function loadLegalConfig(): LegalConfig {
  return readYamlFile<LegalConfig>(path.join('src', 'content', 'legal.yaml'));
}

export function getEnabledNavigation(config: SiteConfig): NavItem[] {
  return config.navigation.filter((item) => item.enabled);
}

export function getMailto(email: string, subject?: string): string {
  const cleanEmail = email.trim();
  if (!subject) return `mailto:${cleanEmail}`;
  return `mailto:${cleanEmail}?subject=${encodeURIComponent(subject)}`;
}
