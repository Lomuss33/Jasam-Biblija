export function normalizeLibraryText(text) {
  return String(text ?? '')
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .replace(/[đĐ]/gu, 'd')
    .toLocaleLowerCase('hr');
}

export function filterLibraryBooks(books, { query = '', group = '', status = '' } = {}) {
  const normalizedQuery = normalizeLibraryText(query.trim());
  return books.filter(book => {
    if (group && book.group !== group) return false;
    if (status && book.status !== status) return false;
    if (!normalizedQuery) return true;
    const haystack = normalizeLibraryText(
      `${book.request} ${book.group} ${(book.findings || []).map(f => `${f.translator || ''} ${f.edition_title || ''}`).join(' ')}`
    );
    return haystack.includes(normalizedQuery);
  });
}

export function batchQueryForBook(batch, bookId) {
  if (!batch || !Array.isArray(batch.book_ids) || !Array.isArray(batch.queries)) return null;
  const index = batch.book_ids.indexOf(bookId);
  return index >= 0 && index < batch.queries.length ? batch.queries[index] : null;
}
