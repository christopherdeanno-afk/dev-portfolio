import { diffLines } from 'diff';

interface Hunk {
  /** base range replaced, [start, end) in base line indices; start===end is a pure insertion before `start` */
  start: number;
  end: number;
  lines: string[];
}

/** Turn a base→side line diff into hunks over base indices. */
function hunks(base: string, side: string): Hunk[] {
  const out: Hunk[] = [];
  let pos = 0;
  let cur: Hunk | null = null;
  for (const p of diffLines(base, side)) {
    const lines = p.value.split('\n');
    if (lines[lines.length - 1] === '') lines.pop();
    if (p.added || p.removed) {
      if (!cur) cur = { start: pos, end: pos, lines: [] };
      if (p.added) cur.lines.push(...lines);
      else {
        cur.end = pos + lines.length;
        pos += lines.length;
      }
    } else {
      if (cur) out.push(cur);
      cur = null;
      pos += lines.length;
    }
  }
  if (cur) out.push(cur);
  return out;
}

const same = (a: string[], b: string[]) => a.length === b.length && a.every((x, i) => x === b[i]);

/**
 * Line-based three-way merge (diff3 semantics). Non-overlapping hunks from
 * both sides are applied; overlapping hunks with different results become
 * conflict blocks. Prose edits rarely overlap, so most conflicts auto-resolve.
 */
export function merge3(base: string, mine: string, theirs: string): { text: string; conflicts: number } {
  if (mine === theirs) return { text: mine, conflicts: 0 };
  if (base === mine) return { text: theirs, conflicts: 0 };
  if (base === theirs) return { text: mine, conflicts: 0 };

  const baseLines = base.split('\n');
  const A = hunks(base, mine);
  const B = hunks(base, theirs);
  const out: string[] = [];
  let conflicts = 0;
  let pos = 0;
  let i = 0;
  let j = 0;

  const emitBase = (to: number) => {
    for (; pos < to; pos++) out.push(baseLines[pos]!);
  };

  while (i < A.length || j < B.length) {
    const a = A[i];
    const b = B[j];
    if (a && (!b || a.end < b.start || (a.end === b.start && a.start !== b.start && a.end !== a.start))) {
      // a strictly before b
      emitBase(a.start);
      out.push(...a.lines);
      pos = a.end;
      i++;
      continue;
    }
    if (b && (!a || b.end < a.start || (b.end === a.start && b.start !== a.start && b.end !== b.start))) {
      emitBase(b.start);
      out.push(...b.lines);
      pos = b.end;
      j++;
      continue;
    }
    // overlapping (or same insertion point): gather the full overlapping region from both sides
    let start = Math.min(a!.start, b!.start);
    let end = Math.max(a!.end, b!.end);
    const ga: Hunk[] = [];
    const gb: Hunk[] = [];
    for (;;) {
      let grew = false;
      while (i < A.length && A[i]!.start <= end && (A[i]!.start < end || A[i]!.start === A[i]!.end || A[i]!.start === start)) {
        ga.push(A[i]!);
        end = Math.max(end, A[i]!.end);
        start = Math.min(start, A[i]!.start);
        i++;
        grew = true;
      }
      while (j < B.length && B[j]!.start <= end && (B[j]!.start < end || B[j]!.start === B[j]!.end || B[j]!.start === start)) {
        gb.push(B[j]!);
        end = Math.max(end, B[j]!.end);
        start = Math.min(start, B[j]!.start);
        j++;
        grew = true;
      }
      if (!grew) break;
    }
    emitBase(start);
    const sideText = (g: Hunk[]) => {
      const lines: string[] = [];
      let p = start;
      for (const h of g) {
        for (; p < h.start; p++) lines.push(baseLines[p]!);
        lines.push(...h.lines);
        p = h.end;
      }
      for (; p < end; p++) lines.push(baseLines[p]!);
      return lines;
    };
    const ma = sideText(ga);
    const mb = sideText(gb);
    if (same(ma, mb)) out.push(...ma);
    else {
      conflicts++;
      out.push('<<<<<<< mine', ...ma, '=======', ...mb, '>>>>>>> disk');
    }
    pos = end;
  }
  emitBase(baseLines.length);
  return { text: out.join('\n'), conflicts };
}
