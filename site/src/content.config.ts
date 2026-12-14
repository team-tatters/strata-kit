import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { docsLoader, i18nLoader } from '@astrojs/starlight/loaders';
import { docsSchema, i18nSchema } from '@astrojs/starlight/schema';

// The pages carry the fields the public projection reads: status (only ready pages are published) and, on English
// pages, translated_from (the fingerprint of the Korean source). A fingerprint can be all digits, so coerce it.
const projection = z.object({
  status: z.enum(['draft', 'ready']).optional(),
  translated_from: z.coerce.string().optional(),
});

// Starlight's UI strings for zh-Hans. Starlight ships Simplified Chinese as zh-CN and does not match the zh-Hans tag
// the docs use (DEC-2026-12-08-04), so src/content/i18n/zh-Hans.json carries the same strings under that tag.
export const collections = {
  i18n: defineCollection({ loader: i18nLoader(), schema: i18nSchema() }),
  docs: defineCollection({
    loader: docsLoader(),
    schema: docsSchema({ extend: projection }),
  }),
};
