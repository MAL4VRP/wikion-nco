// Which wiki pages are processed papers that the generated data knows (data.json), as opposed to every other page.
// A processed paper has its own route (src/pages/papers/[key].astro) so that only it loads the paper components and their styles.
import data from '../data/data.json';
import links from '../data/link-data.json';

export const paperKeys = new Set<string>(data.papers.map((p: { key: string }) => p.key));
export const paperKeyOf = (entry: { id: string; data: { type?: string } }): string | undefined => {
  const key = entry.id.replace(/^papers\//, '');
  return entry.data.type === 'paper' && entry.id.startsWith('papers/') && paperKeys.has(key) ? key : undefined;
};

// A processed benchmark or library page that data.json knows. It has its own route too
// (src/pages/benchmarks/[key].astro), with the same layout as a paper.
const BENCHMARKS = 'benchmarks/';
export const benchmarkKeys = new Set<string>((data.benchmarks ?? []).map((b: { key: string }) => b.key));
export const benchmarkKeyOf = (entry: { id: string }): string | undefined => {
  const key = entry.id.slice(BENCHMARKS.length);
  return entry.id.startsWith(BENCHMARKS) && benchmarkKeys.has(key) ? key : undefined;
};

// The paper the menu's "Papers" opens: the first processed paper (alphabetically) that has a linked view with a drawing, so the
// first thing seen is the full page. Not a judgement of which paper is best.
// None when no paper is processed (the last one was moved down to "listed", say): the menu then has no "Papers".
export const defaultPaperKey: string | undefined = [...paperKeys].sort().find((k) => (links as Record<string, { graph?: string | null }>)[k]?.graph) ?? [...paperKeys].sort()[0];

// The label of a section link: a heading such as "Reported results — Table 1 (gap w.r.t. the best value ...)" is cut before " — " and
// before a trailing parenthesis, then to 34 characters; the full heading stays as the link's tooltip. A rule, not a judgement.
export const tocLabel = (text: string): string => {
  let t = text.split(' — ')[0].replace(/\s*\([^)]*\)\s*$/, '').trim() || text.trim();
  return t.length > 34 ? t.slice(0, 33).trimEnd() + '…' : t;
};
