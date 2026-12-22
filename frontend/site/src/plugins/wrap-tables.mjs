// Wrap every <table> in a scrolling container, so a wide wiki table scrolls inside the page instead of widening it.
export default function wrapTables() {
  const walk = (node) => {
    if (!node.children) return;
    node.children = node.children.map((c) => {
      walk(c);
      return c.type === 'element' && c.tagName === 'table'
        ? { type: 'element', tagName: 'div', properties: { className: ['tablewrap'] }, children: [c] }
        : c;
    });
  };
  return (tree) => walk(tree);
}
