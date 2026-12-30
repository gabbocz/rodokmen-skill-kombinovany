// A picture for every chapter that has none of its own: a photograph of someone the chapter tells about, else the
// register entry that names the most of them. No picture repeats within one story; a chapter with neither stays text.
import { photosOfSlug, recordsOf } from './people';
import { site, type Doc, type RecordEntry } from './site';
import { nameBox } from './reading';
import type { Chapter } from './stories';

export type ChapterPicture = { photo?: Doc; record?: RecordEntry; slug: string };

export function chapterPictures(chapters: Chapter[], taken: (i: number) => boolean): Map<number, ChapterPicture> {
  const out = new Map<number, ChapterPicture>();
  const usedPhotos = new Set<string>(), usedRecords = new Set<RecordEntry>();
  for (const c of chapters) {
    if (c.tail || taken(c.i) || c.parts.some((x) => typeof x !== 'string')) continue;
    const photo = c.people.flatMap((slug) => photosOfSlug(slug).filter((d) => d.img.startsWith('foto_') && !usedPhotos.has(d.img)).map((d) => ({ photo: d, slug })))[0];
    if (photo) { usedPhotos.add(photo.photo.img); out.set(c.i, photo); continue; }
    const records = c.people.flatMap((slug) => (site.people[slug] ? recordsOf(site.people[slug]) : [])
      .filter((r) => r.img && !usedRecords.has(r) && nameBox(r, slug)).map((record) => ({ record, slug })));
    const named = (r: RecordEntry) => r.people.filter((s) => c.people.includes(s)).length;
    const best = records.reduce<(typeof records)[number] | null>((a, b) => (!a || named(b.record) > named(a.record) ? b : a), null);
    if (best) { usedRecords.add(best.record); out.set(c.i, best); }
  }
  return out;
}

/** The chapter's text cut after its first paragraph, where its picture stands. */
export function afterOpening(html: string): [string, string] {
  const at = html.indexOf('</p>');
  return at < 0 ? [html, ''] : [html.slice(0, at + 4), html.slice(at + 4)];
}
