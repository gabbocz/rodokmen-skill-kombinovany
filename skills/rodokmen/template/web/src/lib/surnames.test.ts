import { test } from 'node:test';
import assert from 'node:assert/strict';
import { plainSurname, surnameFamilies } from './surnames.ts';

test('women count with the men of the same surname, others stay as written', () => {
  const f = surnameFamilies(['Horáček', 'Horáčková', 'Dvorský', 'Dvorská', 'Klapka', 'Klapková', 'Kubát', 'Kubátová', 'Mlynec (?)', 'Mlyncová', 'Jánošová']);
  assert.equal(f.get('Horáčková'), 'Horáček');
  assert.equal(f.get('Dvorská'), 'Dvorský');
  assert.equal(f.get('Klapková'), 'Klapka');
  assert.equal(f.get('Kubátová'), 'Kubát');
  assert.equal(f.get('Mlyncová'), 'Mlynec');
  assert.equal(f.get('Jánošová'), 'Jánošová');
  assert.equal(plainSurname('Mlynec (?)'), 'Mlynec');
});
