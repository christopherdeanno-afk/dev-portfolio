export type TextChunk = {
  chunkIndex: number;
  startLine: number;
  endLine: number;
  content: string;
};

function normalize(rawText: string): string {
  return rawText.replace(/\r\n/g, "\n").replace(/\r/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
}

export function chunkTextWithLines(rawText: string, maxChars = 1200, overlapChars = 180): TextChunk[] {
  const text = normalize(rawText);
  if (!text) {
    return [];
  }

  const lines = text.split("\n");
  const chunks: TextChunk[] = [];
  let startLineIdx = 0;
  let chunkIndex = 0;

  while (startLineIdx < lines.length) {
    let endLineIdx = startLineIdx;
    let chars = 0;

    while (endLineIdx < lines.length) {
      const nextLen = lines[endLineIdx].length + 1;
      if (endLineIdx > startLineIdx && chars + nextLen > maxChars) {
        break;
      }
      chars += nextLen;
      endLineIdx += 1;
    }

    const content = lines.slice(startLineIdx, endLineIdx).join("\n").trim();
    if (content) {
      chunks.push({
        chunkIndex,
        startLine: startLineIdx + 1,
        endLine: endLineIdx,
        content,
      });
      chunkIndex += 1;
    }

    if (endLineIdx >= lines.length) {
      break;
    }

    let nextStart = endLineIdx;
    let overlap = 0;
    while (nextStart > startLineIdx && overlap < overlapChars) {
      nextStart -= 1;
      overlap += lines[nextStart].length + 1;
    }

    startLineIdx = nextStart <= startLineIdx ? endLineIdx : nextStart;
  }

  return chunks;
}

export function chunkText(rawText: string, maxChars = 1200, overlapChars = 180): string[] {
  return chunkTextWithLines(rawText, maxChars, overlapChars).map((chunk) => chunk.content);
}
