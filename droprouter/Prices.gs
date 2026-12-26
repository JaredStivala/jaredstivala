/**
 * Compare live text model rates for total input and output tokens.
 * The HTTPS request contains no spreadsheet data. The result is in USD.
 * @param {number} input Number of input tokens.
 * @param {number} output Number of output tokens.
 * @param {string} family Optional model ID substring.
 * @return {Array<Array<string|number>>} Models ranked by estimated cost.
 * @customfunction
 */
function DROPROUTER_COST(input, output, family) {
  if (![input, output].every(n => Number.isSafeInteger(n) && n >= 0))
    throw new Error('Enter two nonnegative integer token counts.');
  const response = UrlFetchApp.fetch('https://droprouter.com/v1/models');
  const data = JSON.parse(response.getContentText()).data;
  const part = String(family || '').trim().toLowerCase();
  const rows = [];
  for (const m of data) {
    if (m.kind !== 'text' || m.status !== 'live' || !/^[a-zA-Z0-9][a-zA-Z0-9_.-]*$/.test(m.id) ||
        !m.id.toLowerCase().includes(part)) continue;
    const rates = m.pricing || {};
    const a = rates.input_per_million, b = rates.output_per_million;
    if ([a,b].every(n => Number.isFinite(n) && n >= 0))
      rows.push([m.id, a, b, (a * input + b * output) / 1000000]);
  }
  if (!rows.length) throw new Error('No match. Try another ID or omit the family.');
  rows.sort((a,b) => a[3] - b[3]);
  return [['Model', 'Input USD per 1M', 'Output USD per 1M', 'Estimate USD'], ...rows];
}
