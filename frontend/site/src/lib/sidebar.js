// The wiki sidebar of one top folder, as a tree: its pages, then its subfolders, each with its own pages. So the pages of
// components/blocks and components/roles are listed under their own subheading and not in one list.

// entries: the pages of the top folder `top` ('' for the root), each with an id such as 'components/blocks/lstm'.
export function sidebarTree(entries, top) {
  const node = (name) => ({ name, index: null, pages: [], folders: [] });
  const root = node(top);
  for (const entry of [...entries].sort((a, b) => a.id.localeCompare(b.id))) {
    const folders = entry.id.split('/');
    const file = folders.pop();
    if (top) folders.shift();
    let at = root;
    for (const name of folders) {
      let next = at.folders.find((f) => f.name === name);
      if (!next) at.folders.push((next = node(name)));
      at = next;
    }
    if (file === 'index') at.index = entry;
    else at.pages.push(entry);
  }
  const sort = (n) => { n.folders.sort((a, b) => a.name.localeCompare(b.name)).forEach(sort); return n; };
  return sort(root);
}

// Whether the page `id` is in this folder or in one of its subfolders.
export const holds = (node, id) => node.index?.id === id || node.pages.some((e) => e.id === id) || node.folders.some((f) => holds(f, id));

// The subheading of a subfolder that has no index.md: 'learned-solvers' is 'Learned solvers'.
export const folderLabel = (name) => (name.charAt(0).toUpperCase() + name.slice(1)).replaceAll('-', ' ');
