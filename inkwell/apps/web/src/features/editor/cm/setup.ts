import { closeBrackets } from '@codemirror/autocomplete';
import { defaultKeymap, history, historyKeymap, indentWithTab } from '@codemirror/commands';
import { markdown, markdownLanguage } from '@codemirror/lang-markdown';
import { bracketMatching, indentOnInput } from '@codemirror/language';
import { highlightSelectionMatches, search, searchKeymap } from '@codemirror/search';
import { Compartment, EditorState, type Extension } from '@codemirror/state';
import { EditorView, drawSelection, dropCursor, highlightSpecialChars, keymap, rectangularSelection, crosshairCursor } from '@codemirror/view';
import { liveMarkdown } from './liveMarkdown';

export const spellcheckCompartment = new Compartment();

/** Typography from CSS variables set by the Editor (config-driven). CM's own base theme sets monospace; this overrides it with equal-or-higher specificity. */
const proseTheme = EditorView.theme({
  '&': { height: '100%', backgroundColor: 'transparent' },
  '.cm-scroller': { fontFamily: 'var(--editor-font)', fontSize: 'var(--editor-size)', lineHeight: 'var(--editor-line-height)' },
  '.cm-content': { maxWidth: 'var(--editor-width)', margin: '0 auto', padding: '0 2rem', fontFamily: 'inherit' },
  '.cm-line': { padding: '0' },
  '&.cm-focused': { outline: 'none' },
});
export const readOnlyCompartment = new Compartment();

export interface EditorCallbacks {
  onDocChanged: (view: EditorView) => void;
  onSelectionChanged?: (view: EditorView) => void;
  onSave: () => void;
  onSceneBreak?: () => void;
}

/** Insert a scene break (`***`) on its own line, with blank lines around it. */
export function insertSceneBreak(view: EditorView): boolean {
  const { from } = view.state.selection.main;
  const line = view.state.doc.lineAt(from);
  const before = line.text.trim() === '' ? '' : '\n\n';
  view.dispatch({ changes: { from: line.to, insert: `${before}***\n\n` }, selection: { anchor: line.to + before.length + 5 } });
  return true;
}

/** Smart typographic quotes and dashes while typing prose (off inside front matter / code). */
const smartTypography = EditorView.inputHandler.of((view, from, to, text) => {
  if (text !== '"' && text !== "'" && text !== '-') return false;
  const state = view.state;
  const line = state.doc.lineAt(from);
  // skip front matter and fenced code
  const head = state.doc.sliceString(0, Math.min(state.doc.length, 4));
  if (head.startsWith('---')) {
    const close = state.doc.toString().indexOf('\n---', 3);
    if (close >= 0 && from <= close + 4) return false;
  }
  const beforeChar = from > 0 ? state.doc.sliceString(from - 1, from) : '';
  const beforeTwo = from > 1 ? state.doc.sliceString(from - 2, from) : '';
  let insert: string | null = null;
  if (text === '-' && beforeChar === '-' && beforeTwo !== '--') {
    // "--" → em dash
    view.dispatch({ changes: { from: from - 1, to, insert: '—' }, selection: { anchor: from } });
    return true;
  }
  if (text === '"' || text === "'") {
    const opening = from === line.from || /[\s(\[{—–"'\u2018\u201c]/.test(beforeChar);
    insert = text === '"' ? (opening ? '“' : '”') : opening ? '‘' : '’';
  }
  if (insert === null) return false;
  view.dispatch({ changes: { from, to, insert }, selection: { anchor: from + insert.length } });
  return true;
});

export function createEditorState(doc: string, cb: EditorCallbacks, opts: { spellcheck: boolean; readOnly?: boolean; smartTypography?: boolean }): EditorState {
  const ext: Extension[] = [
    highlightSpecialChars(),
    history(),
    drawSelection(),
    dropCursor(),
    EditorState.allowMultipleSelections.of(true),
    indentOnInput(),
    bracketMatching(),
    closeBrackets(),
    rectangularSelection(),
    crosshairCursor(),
    highlightSelectionMatches(),
    search({ top: true }),
    markdown({ base: markdownLanguage, addKeymap: true }),
    // live styling replaces the generic syntax highlighter: prose should look like prose, not code
    liveMarkdown,
    proseTheme,
    EditorView.lineWrapping,
    spellcheckCompartment.of(EditorView.contentAttributes.of({ spellcheck: opts.spellcheck ? 'true' : 'false', autocorrect: 'off', autocapitalize: 'sentences' })),
    readOnlyCompartment.of(EditorState.readOnly.of(!!opts.readOnly)),
    keymap.of([
      { key: 'Mod-s', run: () => (cb.onSave(), true), preventDefault: true },
      { key: 'Mod-Enter', run: (v) => insertSceneBreak(v) },
      ...searchKeymap,
      ...historyKeymap,
      ...defaultKeymap,
      indentWithTab,
    ]),
    EditorView.updateListener.of((u) => {
      if (u.docChanged) cb.onDocChanged(u.view);
      if (u.selectionSet || u.docChanged) cb.onSelectionChanged?.(u.view);
    }),
  ];
  if (opts.smartTypography !== false) ext.push(smartTypography);
  return EditorState.create({ doc, extensions: ext });
}

/** Offset just after the front-matter block (or 0). Used to start the cursor in the prose. */
export function bodyStart(text: string): number {
  if (!text.startsWith('---')) return 0;
  const m = /^---[ \t]*\r?\n[\s\S]*?\n---[ \t]*(?:\r?\n|$)/.exec(text);
  if (!m) return 0;
  let i = m[0].length;
  while (i < text.length && (text[i] === '\n' || text[i] === '\r')) i++;
  return i;
}

export function countWords(text: string): number {
  const body = text.startsWith('---') ? text.replace(/^---[\s\S]*?\n---\n?/, '') : text;
  const stripped = body.replace(/<!--[\s\S]*?-->/g, ' ').replace(/[#*_>`~\[\]()]/g, ' ');
  const m = stripped.match(/[\p{L}\p{N}'’-]+/gu);
  return m ? m.length : 0;
}
