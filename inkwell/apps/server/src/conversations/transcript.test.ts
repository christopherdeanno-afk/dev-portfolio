import { describe, expect, it } from 'vitest';
import type { Message } from '@inkwell/shared';
import { appendMessageText, parseTranscript, serializeTranscript } from './transcript.js';

const fm = {
  id: 'conv_01ARZ3NDEKTSV4RRFFQ69G5FAV',
  type: 'conversation' as const,
  title: 'Carrier logistics',
  created: '2026-09-28T18:00:00.000Z',
  model: 'gpt-6-astra',
  archived: false,
  pinned: ['bible/technology/ifs-600-piermule.md'],
  excluded: [],
  customField: { keep: true },
};

const messages: Message[] = [
  {
    role: 'user',
    meta: { id: 'msg_01ARZ3NDEKTSV4RRFFQ69G5FAA', ts: '2026-09-28T18:00:12.310Z' },
    text: 'Remember when we figured out why those carriers had already made three trips?\n\nSecond paragraph with `code` and ## not-a-heading inline.',
  },
  {
    role: 'assistant',
    meta: {
      id: 'msg_01ARZ3NDEKTSV4RRFFQ69G5FAB',
      ts: '2026-09-28T18:00:40.002Z',
      model: 'gpt-6-astra',
      responseId: 'resp_abc',
      usage: { input: 48211, output: 612 },
    },
    text: 'Yes — we settled that in *Phosphorus Planning*.\n\n- a list item that must not be mistaken for a source\n\n```md\n## user · fake heading inside a fence\n```',
    sources: [
      { kind: 'conversation', id: 'conv_X', title: 'Phosphorus Planning', messageId: 'msg_Y', tier: 'conversation' },
      { kind: 'document', path: 'books/amber/manuscripts/v2/12-carriers.md', title: 'Chapter 12', revision: '7f3a1b2c3d4e', tier: 'manuscript-current', headingPath: 'scene 3' },
    ],
    investigation: [
      { tool: 'search', summary: '"carriers three trips" (scope: all) → 14 hits' },
      { tool: 'read_document', summary: 'Chapter 12' },
    ],
  },
  {
    role: 'system',
    meta: { id: 'msg_01ARZ3NDEKTSV4RRFFQ69G5FAC', ts: '2026-09-28T18:03:00.000Z', event: 'proposal.accepted', proposal: 'prop_1' },
    text: 'Accepted proposal prop_1 → rev 3b1f2c.',
  },
];

describe('transcript', () => {
  it('round-trips front matter, messages, sources and investigation', () => {
    const text = serializeTranscript({ frontMatter: fm, messages, warnings: [] });
    expect(text.startsWith('---\nid: conv_')).toBe(true);
    expect(text).toContain('## user · 2026-09-28');
    expect(text).toContain('<!-- inkwell:msg {"id":"msg_01ARZ3NDEKTSV4RRFFQ69G5FAA"');
    const back = parseTranscript(text);
    expect(back.warnings).toEqual([]);
    expect(back.frontMatter).toMatchObject(fm);
    expect(back.messages).toHaveLength(3);
    expect(back.messages[0]!.text).toBe(messages[0]!.text);
    expect(back.messages[1]!.text).toBe(messages[1]!.text);
    expect(back.messages[1]!.meta).toEqual(messages[1]!.meta);
    expect(back.messages[1]!.sources).toEqual(messages[1]!.sources);
    expect(back.messages[1]!.investigation).toEqual(messages[1]!.investigation);
    expect(back.messages[2]!.meta.event).toBe('proposal.accepted');
    // idempotent
    expect(serializeTranscript(back)).toBe(text);
  });

  it('appends cheaply and stays parseable', () => {
    const text = serializeTranscript({ frontMatter: fm, messages: messages.slice(0, 1), warnings: [] });
    const appended = appendMessageText(text, messages[1]!);
    const back = parseTranscript(appended);
    expect(back.messages).toHaveLength(2);
    expect(back.messages[1]!.text).toBe(messages[1]!.text);
    expect(appended).toBe(serializeTranscript({ frontMatter: fm, messages: messages.slice(0, 2), warnings: [] }));
  });

  it('tolerates hand-edited transcripts missing metadata', () => {
    const t = parseTranscript(`---\nid: conv_01ARZ3NDEKTSV4RRFFQ69G5FAV\ntype: conversation\ntitle: Hand\n---\n\n## user\n\nhello\n\n## assistant\n\nhi there\n`);
    expect(t.messages).toHaveLength(2);
    expect(t.messages[0]!.text).toBe('hello');
    expect(t.messages[1]!.role).toBe('assistant');
    expect(t.warnings.length).toBe(2);
  });
});
