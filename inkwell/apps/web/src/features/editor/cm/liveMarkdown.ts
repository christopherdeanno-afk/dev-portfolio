import { syntaxTree } from '@codemirror/language';
import { RangeSetBuilder, StateField, type EditorState, type Extension } from '@codemirror/state';
import { Decoration, EditorView, ViewPlugin, WidgetType, type DecorationSet, type ViewUpdate } from '@codemirror/view';
import type { SyntaxNode } from '@lezer/common';

/**
 * Obsidian-style live Markdown: content is styled, syntax markers are hidden
 * unless the selection touches the enclosing node. Lossless — the document
 * text is never changed by this plugin.
 */

const marks = {
  h: [1, 2, 3, 4, 5, 6].map((n) => Decoration.mark({ class: `cm-md-h${n}` })),
  em: Decoration.mark({ class: 'cm-md-em' }),
  strong: Decoration.mark({ class: 'cm-md-strong' }),
  strike: Decoration.mark({ class: 'cm-md-strike' }),
  code: Decoration.mark({ class: 'cm-md-code' }),
  mark: Decoration.mark({ class: 'cm-md-mark' }),
  quote: Decoration.mark({ class: 'cm-md-quote' }),
  link: Decoration.mark({ class: 'cm-md-link' }),
  comment: Decoration.mark({ class: 'cm-md-comment' }),
  frontmatter: Decoration.mark({ class: 'cm-md-frontmatter' }),
  hidden: Decoration.replace({}),
};

class SceneBreakWidget extends WidgetType {
  toDOM() {
    const el = document.createElement('span');
    el.className = 'cm-md-scenebreak';
    el.textContent = '* * *';
    return el;
  }
  ignoreEvent() {
    return false;
  }
}
class HrWidget extends WidgetType {
  toDOM() {
    const el = document.createElement('span');
    el.className = 'cm-md-hr';
    return el;
  }
}
class FrontMatterWidget extends WidgetType {
  constructor(readonly summary: string) {
    super();
  }
  toDOM() {
    const el = document.createElement('span');
    el.className = 'cm-md-frontmatter-hidden';
    el.textContent = this.summary;
    el.title = 'Click to edit metadata';
    return el;
  }
  eq(o: FrontMatterWidget) {
    return o.summary === this.summary;
  }
}

const sceneBreak = Decoration.replace({ widget: new SceneBreakWidget() });
const hr = Decoration.replace({ widget: new HrWidget() });

function touches(view: EditorView, from: number, to: number): boolean {
  for (const r of view.state.selection.ranges) if (r.from <= to && r.to >= from) return true;
  return false;
}

/** Front matter is a `---` fenced block at the very start of the document. */
function frontMatterRange(state: EditorState): { from: number; to: number } | null {
  const doc = state.doc;
  if (doc.lines < 2 || doc.line(1).text.trim() !== '---') return null;
  for (let i = 2; i <= Math.min(doc.lines, 200); i++) {
    const l = doc.line(i);
    if (/^---\s*$/.test(l.text)) return { from: 0, to: l.to };
  }
  return null;
}

function frontMatterSummary(state: EditorState, to: number): string {
  const text = state.doc.sliceString(0, to);
  const title = /^title:\s*(.+)$/m.exec(text)?.[1]?.trim();
  const type = /^type:\s*(.+)$/m.exec(text)?.[1]?.trim();
  const status = /^status:\s*(.+)$/m.exec(text)?.[1]?.trim();
  return ['⋯ metadata', type, title ? `“${title.replace(/^["']|["']$/g, '')}”` : '', status].filter(Boolean).join(' · ');
}

function build(view: EditorView): DecorationSet {
  const b = new RangeSetBuilder<Decoration>();
  const entries: { from: number; to: number; deco: Decoration }[] = [];
  const add = (from: number, to: number, deco: Decoration) => {
    if (to > from) entries.push({ from, to, deco });
  };

  const fm = frontMatterRange(view.state);

  const tree = syntaxTree(view.state);
  for (const { from, to } of view.visibleRanges) {
    tree.iterate({
      from,
      to,
      enter: (node) => {
        if (fm && node.to <= fm.to) return false;
        const n = node.node;
        const active = touches(view, node.from, node.to);
        switch (node.name) {
          case 'ATXHeading1':
          case 'ATXHeading2':
          case 'ATXHeading3':
          case 'ATXHeading4':
          case 'ATXHeading5':
          case 'ATXHeading6': {
            const level = Number(node.name.slice(-1));
            add(node.from, node.to, marks.h[level - 1]!);
            const m = n.getChild('HeaderMark');
            if (m && !active) add(m.from, Math.min(m.to + 1, node.to), marks.hidden);
            else if (m) add(m.from, m.to, marks.mark);
            return true;
          }
          case 'SetextHeading1':
          case 'SetextHeading2':
            add(node.from, node.to, marks.h[node.name === 'SetextHeading1' ? 0 : 1]!);
            return true;
          case 'Emphasis':
          case 'StrongEmphasis':
          case 'Strikethrough': {
            add(node.from, node.to, node.name === 'Emphasis' ? marks.em : node.name === 'StrongEmphasis' ? marks.strong : marks.strike);
            hideMarks(n, active, add, node.name === 'Strikethrough' ? 'StrikethroughMark' : 'EmphasisMark');
            return true;
          }
          case 'InlineCode': {
            add(node.from, node.to, marks.code);
            hideMarks(n, active, add, 'CodeMark');
            return false;
          }
          case 'Blockquote':
            add(node.from, node.to, marks.quote);
            for (const m of n.getChildren('QuoteMark')) if (!active) add(m.from, Math.min(m.to + 1, node.to), marks.hidden);
            return true;
          case 'HorizontalRule': {
            const text = view.state.doc.sliceString(node.from, node.to).trim();
            const isScene = /^(\*\s*){3,}$/.test(text) || /^(#\s*){3,}$/.test(text);
            if (!active) add(node.from, node.to, isScene ? sceneBreak : hr);
            else add(node.from, node.to, marks.mark);
            return false;
          }
          case 'Link': {
            add(node.from, node.to, marks.link);
            if (!active) {
              const url = n.getChild('URL');
              const openB = n.getChild('LinkMark');
              if (url && openB) {
                // hide "](url)" and the leading "["
                add(openB.from, openB.to, marks.hidden);
                const closeIdx = view.state.doc.sliceString(node.from, node.to).indexOf('](');
                if (closeIdx >= 0) add(node.from + closeIdx, node.to, marks.hidden);
              }
            }
            return false;
          }
          case 'Comment':
          case 'CommentBlock':
          case 'HTMLBlock':
            add(node.from, node.to, marks.comment);
            return false;
          case 'FencedCode':
            add(node.from, node.to, marks.code);
            return false;
          case 'Escape':
            if (!active) add(node.from, node.from + 1, marks.hidden);
            return false;
          default:
            return true;
        }
      },
    });
  }
  entries.sort((a, c) => a.from - c.from || (a.deco.spec.widget ? -1 : 0) - (c.deco.spec.widget ? -1 : 0));
  // RangeSetBuilder requires sorted, non-overlapping-start order; identical starts are allowed when added in order.
  let lastFrom = -1;
  let lastTo = -1;
  for (const e of entries) {
    if (e.from < lastFrom) continue;
    if (e.from === lastFrom && e.to === lastTo && e.deco.spec.widget) continue;
    b.add(e.from, e.to, e.deco);
    lastFrom = e.from;
    lastTo = e.to;
  }
  return b.finish();
}

function hideMarks(n: SyntaxNode, active: boolean, add: (f: number, t: number, d: Decoration) => void, markName: string) {
  for (const m of n.getChildren(markName)) add(m.from, m.to, active ? marks.mark : marks.hidden);
}

/**
 * Multi-line replace decorations must come from a StateField (not a ViewPlugin).
 * Collapses the front-matter block to a one-line summary unless the selection is inside it.
 */
const frontMatterField = StateField.define<DecorationSet>({
  create: (state) => fmDecorations(state),
  update: (deco, tr) => (tr.docChanged || tr.selection ? fmDecorations(tr.state) : deco),
  provide: (f) => EditorView.decorations.from(f),
});

function fmDecorations(state: EditorState): DecorationSet {
  const fm = frontMatterRange(state);
  if (!fm) return Decoration.none;
  const inside = state.selection.ranges.some((r) => r.from <= fm.to && r.to >= fm.from);
  const b = new RangeSetBuilder<Decoration>();
  if (inside) b.add(fm.from, fm.to, marks.frontmatter);
  else b.add(fm.from, fm.to, Decoration.replace({ widget: new FrontMatterWidget(frontMatterSummary(state, fm.to)) }));
  return b.finish();
}

export const liveMarkdown: Extension = [
  frontMatterField,
  ViewPlugin.fromClass(
    class {
      decorations: DecorationSet;
      constructor(view: EditorView) {
        this.decorations = build(view);
      }
      update(u: ViewUpdate) {
        if (u.docChanged || u.viewportChanged || u.selectionSet || syntaxTree(u.startState) !== syntaxTree(u.state)) this.decorations = build(u.view);
      }
    },
    { decorations: (v) => v.decorations },
  ),
  EditorView.baseTheme({}),
];
