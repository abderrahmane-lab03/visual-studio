import { addChrome, addCard, addImageFit, addImageSlot, addKpiCard, addPill } from './_shared.mjs';

/**
 * Pattern 12: Industrial Case Study (Site Context + Field Evidence + Quantified Impact)
 */
export function render(slide, data, ctx) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const mainH = 3.55;
  const leftW = 7.45;

  // Left: site visual or field curve
  addCard(slide, { x: grid.marginX, y: topY, w: leftW, h: mainH, fill: colors.surface, borderColor: colors.border }, tokens);
  if (p.siteHeader) {
    addPill(slide, p.siteHeader, { x: grid.marginX + 0.18, y: topY + 0.16, w: 2.8, h: 0.28, tone: 'teal' }, tokens);
  }
  if (p.visualPath) {
    addImageFit(slide, p.visualPath, { x: grid.marginX + 0.18, y: topY + 0.52, w: leftW - 0.36, h: mainH - 0.68 }, baseDir);
  } else if (p.imageSlot) {
    addImageSlot(slide, p.imageSlot, { x: grid.marginX + 0.18, y: topY + 0.52, w: leftW - 0.36, h: mainH - 0.68 }, tokens);
  }

  // Right: impact KPIs stacked
  const rx = grid.marginX + leftW + 0.24;
  const rw = grid.contentWidth - leftW - 0.24;
  const kpis = (p.impactKpis || []).slice(0, 3);
  const gap = 0.16;
  const kh = (mainH - gap * Math.max(0, kpis.length - 1)) / Math.max(1, kpis.length);
  kpis.forEach((k, idx) => {
    addKpiCard(slide, k, { x: rx, y: topY + idx * (kh + gap), w: rw, h: kh }, tokens);
  });

  // Bottom engineering note card
  if (p.engineeringNote) {
    const ny = topY + mainH + 0.22;
    const nh = grid.bodyZone.maxY - ny;
    addCard(slide, { x: grid.marginX, y: ny, w: grid.contentWidth, h: nh, fill: colors.surface, borderColor: colors.border }, tokens);
    slide.addText(p.engineeringNote, {
      x: grid.marginX + 0.24,
      y: ny + 0.14,
      w: grid.contentWidth - 0.48,
      h: nh - 0.28,
      fontFace: typography.fontFamily,
      fontSize: 11.5,
      color: colors.textSecondary,
      valign: 'middle',
      margin: 0,
    });
  }
}
