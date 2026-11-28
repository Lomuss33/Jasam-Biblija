import { test } from 'node:test';
import assert from 'node:assert/strict';
import { filterDocuments, normalizeFoldedText } from './app-state.mjs';

test('normalizeFoldedText folds Croatian/Bosnian diacritics including đ/Đ', () => {
  assert.equal(normalizeFoldedText('Šarić · Čitanje · Život · Đuro · Evanđelje'), 'saric · citanje · zivot · duro · evandelje');
  assert.equal(normalizeFoldedText(null), '');
});

test('filterDocuments matches folded diacritics across title, category, and body text', () => {
  const entries = [
    { doc: { id: 'language', title: 'Hercegovački jezični vodič', category: 'Jezik' }, text: 'Sačuvaj svjet, vrjeme, covik, razumit.' },
    { doc: { id: 'next', title: 'Sljedeći koraci', category: 'Radni plan' }, text: 'Usporedi izdanja: Evanđelje i Đuro Daničić.' },
  ];
  assert.deepEqual(filterDocuments(entries, 'jezicni vodic').map(d => d.id), ['language']);
  assert.deepEqual(filterDocuments(entries, 'hercegovacki').map(d => d.id), ['language']);
  assert.deepEqual(filterDocuments(entries, 'evandelje').map(d => d.id), ['next']);
  assert.deepEqual(filterDocuments(entries, 'duro danicic').map(d => d.id), ['next']);
  assert.deepEqual(filterDocuments(entries, '   ').map(d => d.id), ['language', 'next']);
  assert.deepEqual(filterDocuments(entries, 'nepostojece'), []);
});
