import test from 'node:test';
import assert from 'node:assert/strict';
import { hereText, hereWords } from './house-text.ts';

test('a job written with the house number says only the job on the page of that house', () => {
  assert.equal(hereText('řezník a hostinský v Horní Lhotě čp. 70', '70', 'bydlel tu'), 'řezník a hostinský');
  assert.equal(hereText('pasekář ve Lhotě čp. 19, pasekář ve Lhotě', '19', ''), 'pasekář');
  assert.equal(hereText('bydlela ve Lhotě čp. 12', '12', 'x'), 'x');
  assert.equal(hereText('Lhota čp. 12', '12', 'x'), 'x');
  assert.equal(hereText('služebná u Nováků v čp. 57', '57', 'x'), 'služebná u Nováků');
  assert.equal(hereText('syn Josefa Nováka z čp. 57', '57', 'x'), 'syn Josefa Nováka');
  assert.equal(hereText('Vdova po Janu Koubovi v čp. 3', '3', 'x'), 'Vdova po Janu Koubovi');
  assert.equal(hereText('kovář ve Lhotě čp. 120', '12', 'x'), 'kovář ve Lhotě čp. 120');
});

test('the number of the house itself becomes "tady" or goes away', () => {
  assert.equal(hereWords('v čp. 57 se mu rodily děti', '57'), 'tady se mu rodily děti');
  assert.equal(hereWords('koupil grunt čp. 57 od souseda z čp. 5', '57'), 'koupil grunt od souseda z čp. 5');
  assert.equal(hereWords('v čp. 571', '57'), 'v čp. 571');
  assert.equal(hereWords('V čp. 57 se narodil Josef. Do čp. 57 se přiženil roku 1930.', '57'), 'Tady se narodil Josef. Do čp. 57 se přiženil roku 1930.');
  assert.equal(hereWords('odešla z čp. 57. Na čp. 57 byla hospoda.', '57'), 'odešla z čp. 57. Na čp. 57 byla hospoda.');
  assert.equal(hereWords('koupil grunt čp. 12a a žil v čp. 5/7', '12'), 'koupil grunt čp. 12a a žil v čp. 5/7');
  assert.equal(hereWords('chalupa čp. 94, později v čp. 176', '94, 176'), 'chalupa, později tady');
});
