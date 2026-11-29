export function normalizeFoldedText(value = '') {
  return String(value ?? '')
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .replace(/[đĐ]/g, 'd')
    .toLocaleLowerCase('hr');
}

export function filterDocuments(entries = [], query = '') {
  const term = normalizeFoldedText(query).trim();
  if (!term) return entries.map(entry => entry.doc);
  return entries
    .filter(({ doc, text }) => normalizeFoldedText(`${doc.title} ${doc.category} ${text || ''}`).includes(term))
    .map(entry => entry.doc);
}
