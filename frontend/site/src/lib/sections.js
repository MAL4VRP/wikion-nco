// The section links of a paper page are the same list for every paper, so they can be compared across papers; a section the paper does
// not have is shown grey and does not link. The list is the headings that almost all paper pages share, in the order they usually come
// (display convention: the rules fix only five of them: Training environment & reward, Code repository, Components,
// Paper vs. implementation consistency, Code). The "Training" and "Cross-references" entries were
// dropped on 2026-12-08: the rules ask for neither (training belongs in "Training environment & reward"), and the pages
// written since do without them (13 of 22 papers each).
// A paper's own heading is matched to an entry by its start, case-insensitively:
// "Reported results — Table 1 (...)" and "Reported results (paper)" are both "Reported results". Headings that match nothing,
// or a second one that matches an entry already taken, are listed below the fixed list, apart, under "Paper-specific sections", so that no heading is hidden.
export const SECTIONS = [
  { label: 'Citation', re: /^citation\b/i },
  { label: 'Code repository', re: /^code repository\b/i },
  { label: 'Problem(s) addressed', re: /^problems?(\(s\))? addressed\b/i },
  { label: 'Input features', re: /^inputs?\b/i },
  { label: 'Architecture / structure', re: /^architecture\b/i },
  { label: 'Inference / decoding', re: /^inference\b/i },
  { label: 'Reported results', re: /^(reported )?results\b/i },
  { label: 'Limitations / notes', re: /^limitations\b/i },
  { label: 'Training environment & reward', re: /^training environment\b/i },
  { label: 'Paper vs. implementation consistency', re: /^paper vs\.? implementation\b/i },
  { label: 'Code', re: /^code$/i },
  { label: 'Components', re: /^components\b/i },
];

// The same for benchmark and library pages, from the headings the existing ones share (a display convention: no rule fixes them).
export const BENCHMARK_SECTIONS = [
  { label: 'What it provides', re: /^what it provides\b/i },
  { label: 'Training environment', re: /^training environment\b/i },
  { label: 'Evaluation setup', re: /^evaluation setup\b/i },
  { label: 'Experimental findings', re: /^experimental findings\b/i },
  { label: 'Cautions when using it', re: /^cautions\b/i },
  { label: 'Code repository', re: /^code repository\b/i },
  { label: 'Paper vs. implementation consistency', re: /^paper vs\.? implementation\b/i },
  { label: 'Disagreements with processed papers', re: /^disagreements\b/i },
  { label: 'Stated limitations', re: /^(stated )?limitations\b/i },
  { label: 'Citation', re: /^citation\b/i },
];

// headings: [{ text, slug }] (the page's `##` headings, in order).
// Returns { items: [{ label, heading|null }] in the fixed order, other: [heading] in page order }.
export function layoutSections(headings, sections = SECTIONS) {
  const taken = new Set();
  const items = sections.map((s) => {
    const h = headings.find((x) => !taken.has(x) && s.re.test(x.text.trim()));
    if (h) taken.add(h);
    return { label: s.label, heading: h ?? null };
  });
  return { items, other: headings.filter((h) => !taken.has(h)) };
}
