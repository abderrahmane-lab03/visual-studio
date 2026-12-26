import { addChrome, addCard, addPill, addKpiCard, resolveTone } from './_shared.mjs';

/**
 * Pattern 04: Single Large KPI / Dominant Engineering Metric
 */
export function render(slide, data, ctx) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const heroH = 3.2;
  const pal = resolveTone(p.tone || 'primary', colors);

  addCard(slide, { x: grid.marginX, y: topY, w: grid.contentWidth, h: heroH, fill: colors.surface, borderColor: colors.border }, tokens);

  if (p.deltaBadge) {
    addPill(slide, p.deltaBadge, { x: grid.marginX + 0.35, y: topY + 0.28, w: 2.3, h: 0.34, tone: p.tone || 'primary' }, tokens);
  }

  slide.addText(`${p.kpiValue || ''} ${p.kpiUnit || ''}`.trim(), {
    x: grid.marginX + 0.35,
    y: topY + 0.76,
    w: grid.contentWidth - 0.7,
    h: 1.25,
    fontFace: typography.fontFamily,
    fontSize: 58,
    bold: true,
    color: pal.fg,
    valign: 'middle',
    margin: 0,
  });

  slide.addText(p.kpiLabel || '', {
    x: grid.marginX + 0.35,
    y: topY + 2.08,
    w: grid.contentWidth - 0.7,
    h: 0.42,
    fontFace: typography.fontFamily,
    fontSize: 16,
    bold: true,
    color: colors.textPrimary,
    margin: 0,
  });

  if (p.context) {
    slide.addText(p.context, {
      x: grid.marginX + 0.35,
      y: topY + 2.52,
      w: grid.contentWidth - 0.7,
      h: 0.45,
      fontFace: typography.fontFamily,
      fontSize: 11.5,
      color: colors.textSecondary,
      margin: 0,
    });
  }

  const cards = (p.supportingCards || []).slice(0, 3);
  if (cards.length > 0) {
    const sy = topY + heroH + 0.24;
    const sh = grid.bodyZone.maxY - sy;
    const gap = 0.22;
    const cw = (grid.contentWidth - gap * (cards.length - 1)) / cards.length;
    cards.forEach((c, idx) => {
      addKpiCard(slide, c, { x: grid.marginX + idx * (cw + gap), y: sy, w: cw, h: sh }, tokens);
    });
  }
}
