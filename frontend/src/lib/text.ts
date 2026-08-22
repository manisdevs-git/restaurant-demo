export function cleanDisplayText(value: string): string {
  if (!value) {
    return value;
  }

  let text = value;
  for (let attempt = 0; attempt < 3; attempt += 1) {
    if (!/[ÃÂ]/.test(text)) {
      break;
    }
    try {
      const bytes = Uint8Array.from(text, (character) => character.charCodeAt(0) & 0xff);
      const next = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
      if (!next || next === text) {
        break;
      }
      text = next;
    } catch {
      break;
    }
  }

  return text.replace(/\u00A0/g, " ").replace(/\s+/g, " ").trim();
}

export function alignSummaryCount(summary: string, count: number): string {
  if (!summary || count < 1) {
    return summary;
  }
  return summary
    .replace(/\btop\s+\d+\b/gi, `top ${count}`)
    .replace(
      /\b\d+\s+(?:[\w-]+\s+)?restaurant recommendations?\b/gi,
      `${count} restaurant recommendation${count === 1 ? "" : "s"}`,
    );
}
