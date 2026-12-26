import { addChrome, addCard, addPill } from './_shared.mjs';

/**
 * Pattern 16: References & Data Provenance Traceability Table
 */
export function render(slide, data, ctx) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const legend = p.provenanceLegend || [];
  let tableY = topY;

  if (legend.length > 0) {
    const pillW = 1.65;
    const gap = 0.16;
    legend.forEach((lg, idx) => {
      addPill(slide, lg.tag, { x: grid.marginX + idx * (pillW + gap), y: topY, w: pillW, h: 0.3, tone: lg.tone || 'primary' }, tokens);
    });
    tableY = topY + 0.46;
  }

  const tableH = grid.bodyZone.maxY - tableY;
  const refs = p.references || [];
  const rows = [
    [
      { text: 'ID', options: { bold: true, color: colors.textPrimary, fill: { color: colors.canvas }, align: 'center', valign: 'middle' } },
      { text: 'Source / Référence', options: { bold: true, color: colors.textPrimary, fill: { color: colors.canvas }, align: 'center', valign: 'middle' } },
      { text: 'Éléments couverts', options: { bold: true, color: colors.textPrimary, fill: { color: colors.canvas }, align: 'center', valign: 'middle' } },
      { text: 'Tag', options: { bold: true, color: colors.textPrimary, fill: { color: colors.canvas }, align: 'center', valign: 'middle' } },
      { text: 'Statut de vérification', options: { bold: true, color: colors.textPrimary, fill: { color: colors.canvas }, align: 'center', valign: 'middle' } },
    ],
    ...refs.map((r) => [
      { text: r.id || '', options: { bold: true, color: colors.accentPrimary, fill: { color: colors.accentPrimaryLight }, align: 'center', valign: 'middle' } },
      { text: r.source || '', options: { bold: true, color: colors.textPrimary, align: 'center', valign: 'middle' } },
      { text: r.scope || '', options: { color: colors.textSecondary, align: 'center', valign: 'middle' } },
      { text: r.tag || '', options: { bold: true, color: colors.accentTeal, fill: { color: colors.accentTealLight }, align: 'center', valign: 'middle' } },
      { text: r.verification || '', options: { color: colors.textSecondary, align: 'center', valign: 'middle' } },
    ]),
  ];

  addCard(slide, { x: grid.marginX, y: tableY, w: grid.contentWidth, h: tableH, fill: colors.surface, borderColor: colors.border }, tokens);

  slide.addTable(rows, {
    x: grid.marginX + 0.14,
    y: tableY + 0.12,
    w: grid.contentWidth - 0.28,
    h: tableH - 0.24,
    colW: [0.65, 3.3, 3.55, 1.35, grid.contentWidth - 0.28 - 8.85],
    fontFace: typography.fontFamily,
    fontSize: 9.8,
    border: { type: 'solid', color: colors.borderSubtle, pt: 0.5 },
    align: 'center',
    valign: 'middle',
    margin: [0.04, 0.08, 0.04, 0.08],
  });
}
