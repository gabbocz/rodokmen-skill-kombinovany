// One era set for the whole site: the eras of doby.json, which carry the texts and images. Add, rename or move eras
// there; their dates, overlaps included, are read by era-spans.ts.
// Two eras that share a year ("1914–1918" then "1918–1938") are settled by the day the turn happened ("od"): war from
// 28 July 1914, republic from 28 October 1918, occupation from 15 March 1939, after the war from 9 May 1945. An event
// dated only by a year counts as mid-year (1918 = war, 1945 = after).
import doby from '../data/doby.json';
import { eraAt, eraSpans } from './era-spans';
export { dec, type When } from './era-spans';

/** Every era with its decimal start and end, in order of the start. */
export const ERA_SPANS = eraSpans((doby as { epochy: { id: string; roky: string; od?: string; do?: string }[] }).epochy, 1970);

/** Era id for a decimal year; prefer = the era an event names itself, used where eras overlap. */
export const eraIdAt = (x: number, prefer?: string): string => ERA_SPANS[eraAt(ERA_SPANS, x, prefer)].id;
