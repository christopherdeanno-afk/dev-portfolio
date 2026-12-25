import { describe, expect, it } from 'vitest';
import { merge3 } from './merge3';

const base = ['one', 'two', 'three', 'four', 'five', 'six'].join('\n');

describe('merge3', () => {
  it('trivial cases', () => {
    expect(merge3(base, base, base)).toEqual({ text: base, conflicts: 0 });
    expect(merge3(base, 'x', base).text).toBe('x');
    expect(merge3(base, base, 'y').text).toBe('y');
  });

  it('merges non-overlapping edits from both sides', () => {
    const mine = base.replace('two', 'TWO');
    const theirs = base.replace('five', 'FIVE');
    expect(merge3(base, mine, theirs)).toEqual({ text: base.replace('two', 'TWO').replace('five', 'FIVE'), conflicts: 0 });
  });

  it('merges an insertion with a distant edit', () => {
    const mine = base.replace('three', 'three\nthree-and-a-half');
    const theirs = base.replace('six', 'SIX');
    const r = merge3(base, mine, theirs);
    expect(r.conflicts).toBe(0);
    expect(r.text).toBe(['one', 'two', 'three', 'three-and-a-half', 'four', 'five', 'SIX'].join('\n'));
  });

  it('reports a conflict when both sides change the same line differently', () => {
    const r = merge3(base, base.replace('three', 'mine3'), base.replace('three', 'theirs3'));
    expect(r.conflicts).toBe(1);
    expect(r.text).toContain('<<<<<<< mine\nmine3\n=======\ntheirs3\n>>>>>>> disk');
    expect(r.text.startsWith('one\ntwo\n')).toBe(true);
    expect(r.text.endsWith('four\nfive\nsix')).toBe(true);
  });

  it('identical changes on both sides are not conflicts', () => {
    const both = base.replace('four', 'FOUR');
    expect(merge3(base, both, both.replace('one', 'ONE'))).toEqual({ text: both.replace('one', 'ONE'), conflicts: 0 });
  });

  it('handles appends at end from both sides', () => {
    const r = merge3(base, base + '\nseven', base + '\nSEVEN');
    expect(r.conflicts).toBe(1);
    const r2 = merge3(base, base + '\nseven', base.replace('one', 'ONE'));
    expect(r2).toEqual({ text: base.replace('one', 'ONE') + '\nseven', conflicts: 0 });
  });
});
