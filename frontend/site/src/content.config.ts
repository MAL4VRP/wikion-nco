import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// Every page of the wiki, read in place. Pages without frontmatter (the index.md files and log.md) are allowed.
const wiki = defineCollection({
  loader: glob({
    pattern: '**/*.md',
    base: process.env.WIKI_DIR ?? '../../content/wiki',
    generateId: ({ entry }) => entry.replace(/\.md$/, ''),        // keep the case of keys such as AM_Kool_2019
  }),
  schema: z.object({
    type: z.string().optional(),
    title: z.string().optional(),
    description: z.string().optional(),
    section: z.string().optional(),
    status: z.string().optional(),
  }).passthrough(),
});

export const collections = { wiki };
