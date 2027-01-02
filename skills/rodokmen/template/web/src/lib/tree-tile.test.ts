import test from 'node:test';
import assert from 'node:assert/strict';
import { personTile } from './tree-tile.ts';

const cards = { 1: { pic: '/a.webp' }, 6: { pic: '/b.webp' }, 'jana-1990': { pic: '/c.webp' }, 7: {} };

test('everyone with a portrait gets it: an ancestor, the root and a sibling', () => {
  assert.match(personTile(cards, { id: 6, card: 6, name: 'A', yrs: '', rel: 'děda' }), /<img src="\/b\.webp"/);
  assert.match(personTile(cards, { id: 1, card: 1, name: 'B', yrs: '', us: true }), /is-us has-pic.*<img src="\/a\.webp"/);
  assert.match(personTile(cards, { id: 'jana-1990', card: 'jana-1990', name: 'C', yrs: '', us: true }), /is-us has-pic.*<img src="\/c\.webp"/);
});

test('an ancestor met twice shows the picture of their one card', () => {
  assert.match(personTile(cards, { id: 44, card: 6, name: 'A', yrs: '' }), /data-id="44".*<img src="\/b\.webp"/);
});

test('without a portrait there is no empty frame', () => {
  for (const t of [{ id: 7, card: 7 }, { id: 'x', card: 'x', us: true }]) assert.doesNotMatch(personTile(cards, { ...t, name: 'D', yrs: '' }), /<img|has-pic/);
});

test('names and years are escaped', () => {
  assert.match(personTile(cards, { id: 9, card: 9, name: '<i>', yrs: '"' }), /<b>&lt;i&gt;<\/b><span>&quot;/);
});
