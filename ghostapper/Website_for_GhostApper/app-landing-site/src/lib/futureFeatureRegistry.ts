/**
 * Central registry for intentionally reserved future features.
 *
 * Current MVP behavior:
 * - Future routes render safe informational pages only.
 * - No login, admin tools, email sending, databases, paid hosting, CMS, or ad scripts are active.
 *
 * Future intended behavior:
 * - Contractors can replace individual STUB_ONLY modules without changing public support/legal pages.
 * - Each future feature must update its matching docs file and tests before being marked enabled.
 *
 * Safety / limitations:
 * - Never mark a feature CONFIGURED unless real env vars and real code are present.
 * - Never put secrets in this file. Use .env locally and keep .env out of source zips.
 */

export type StubStatus = 'STUB_ONLY' | 'NOT_CONFIGURED' | 'NOT_IMPLEMENTED' | 'READY_FOR_REVIEW';

export type FutureFeature = {
  key: string;
  title: string;
  route: string;
  status: StubStatus;
  currentMvpBehavior: string;
  futureBehavior: string;
  envVars: string[];
  docsPath: string;
  contractorInstructions: string[];
  testsToAdd: string[];
};

export const futureFeatureRegistry: Record<string, FutureFeature> = {
  blog: {
    key: 'blog',
    title: 'Blog',
    route: '/blog',
    status: 'STUB_ONLY',
    currentMvpBehavior: 'Safe reserved route. No publishing system is active.',
    futureBehavior: 'Add Markdown or YAML-backed posts for app updates, launch notes, and announcements.',
    envVars: [],
    docsPath: 'docs/BLOG_EXPANSION_STUB.md',
    contractorInstructions: ['Choose content format.', 'Add real post rendering.', 'Update route tests.', 'Keep source-zip workflow simple.'],
    testsToAdd: ['Verify /blog renders.', 'Verify draft posts are not publicly linked unless intentionally enabled.']
  },
  news: {
    key: 'news',
    title: 'News',
    route: '/news',
    status: 'STUB_ONLY',
    currentMvpBehavior: 'Safe reserved route for app news. No news feed is active.',
    futureBehavior: 'Render release announcements or public service updates from source-controlled content.',
    envVars: [],
    docsPath: 'docs/BLOG_EXPANSION_STUB.md',
    contractorInstructions: ['Reuse blog content loader or add a separate news collection.', 'Document publishing workflow.'],
    testsToAdd: ['Verify /news renders safely.', 'Verify empty news state is readable.']
  },
  faq: {
    key: 'faq',
    title: 'FAQ',
    route: '/faq',
    status: 'STUB_ONLY',
    currentMvpBehavior: 'Safe reserved route. FAQ content is not finalized.',
    futureBehavior: 'Add app questions, billing guidance, support expectations, and troubleshooting answers.',
    envVars: [],
    docsPath: 'docs/FAQ_STUB.md',
    contractorInstructions: ['Create configurable FAQ content.', 'Confirm answers match the actual app behavior.'],
    testsToAdd: ['Verify /faq renders.', 'Verify FAQ entries come from config.']
  },
  status: {
    key: 'status',
    title: 'System Status',
    route: '/status',
    status: 'STUB_ONLY',
    currentMvpBehavior: 'Safe reserved route. No live uptime monitor is connected.',
    futureBehavior: 'Show manually updated or automated health status for app backend and website.',
    envVars: ['STATUS_SOURCE_PATH optional future local JSON status file'],
    docsPath: 'docs/STATUS_PAGE_STUB.md',
    contractorInstructions: ['Do not claim live monitoring until implemented.', 'Add backend health check only when endpoint exists.'],
    testsToAdd: ['Verify /status renders.', 'Verify status does not claim production uptime without data.']
  },
  account: {
    key: 'account',
    title: 'Account',
    route: '/account',
    status: 'NOT_IMPLEMENTED',
    currentMvpBehavior: 'Safe reserved route. No login, sessions, or account storage exist.',
    futureBehavior: 'Add authenticated account support only when app backend and privacy policy are ready.',
    envVars: ['AUTH_SECRET future only', 'SESSION_STORAGE_PATH future only'],
    docsPath: 'docs/ACCOUNT_DASHBOARD_STUB.md',
    contractorInstructions: ['Do not add fake authentication.', 'Do not store passwords in this static website.'],
    testsToAdd: ['Verify /account renders reserved page.', 'Future: auth tests after real auth exists.']
  },
  dashboard: {
    key: 'dashboard',
    title: 'Dashboard',
    route: '/dashboard',
    status: 'NOT_IMPLEMENTED',
    currentMvpBehavior: 'Safe reserved route. No private dashboard exists.',
    futureBehavior: 'Add user dashboard only after real account/auth backend exists.',
    envVars: ['AUTH_SECRET future only'],
    docsPath: 'docs/ACCOUNT_DASHBOARD_STUB.md',
    contractorInstructions: ['Keep disabled from navigation until authentication is real.', 'Document all user data shown.'],
    testsToAdd: ['Verify /dashboard renders reserved page.', 'Future: dashboard access control tests.']
  },
  admin: {
    key: 'admin',
    title: 'Admin',
    route: '/admin',
    status: 'NOT_IMPLEMENTED',
    currentMvpBehavior: 'Safe reserved route. No admin actions, secrets, or controls exist.',
    futureBehavior: 'Add admin tools only behind real authentication and only if needed.',
    envVars: ['ADMIN_AUTH_SECRET future only'],
    docsPath: 'docs/ADMIN_DASHBOARD_STUB.md',
    contractorInstructions: ['Never expose admin controls publicly.', 'Do not ship default admin passwords.', 'Add access-control tests before enabling.'],
    testsToAdd: ['Verify /admin renders reserved page.', 'Future: unauthenticated users cannot access real admin.']
  },
  emailSettings: {
    key: 'emailSettings',
    title: 'Email Settings',
    route: '/email-settings',
    status: 'STUB_ONLY',
    currentMvpBehavior: 'Safe reserved route. Gmail mailto links are used for contact/support.',
    futureBehavior: 'Connect Porkbun/domain email, SMTP, IMAP, or another provider after credentials and policy decisions exist.',
    envVars: ['SMTP_HOST future only', 'SMTP_PORT future only', 'SMTP_USER future only', 'SMTP_PASSWORD future only', 'SUPPORT_EMAIL future only'],
    docsPath: 'docs/EMAIL_CONNECTOR_STUB.md',
    contractorInstructions: ['Do not build an email server.', 'Do not claim domain email works until tested.', 'Keep secrets out of source zips.'],
    testsToAdd: ['Verify /email-settings renders reserved page.', 'Future: email connector tests with mock provider.']
  }
};

export function getFutureFeature(key: string): FutureFeature {
  return futureFeatureRegistry[key] ?? {
    key,
    title: 'Reserved Feature',
    route: '/',
    status: 'STUB_ONLY',
    currentMvpBehavior: 'Reserved feature key is not registered yet.',
    futureBehavior: 'Add this feature to src/lib/futureFeatureRegistry.ts before implementation.',
    envVars: [],
    docsPath: 'docs/',
    contractorInstructions: ['Register the feature before enabling it.'],
    testsToAdd: ['Add route and behavior tests.']
  };
}
