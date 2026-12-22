// Keep search results clean: KaTeX writes every formula twice (a visual copy and a MathML copy). Search the MathML copy and tell
// Pagefind to skip the visual one.
export default function pagefindIgnoreMath() {
  const walk = (node) => {
    if (node.type === 'element' && Array.isArray(node.properties?.className) && node.properties.className.includes('katex-html')) {
      node.properties.dataPagefindIgnore = '';
    }
    for (const c of node.children ?? []) walk(c);
  };
  return (tree) => walk(tree);
}
