import { addChrome, addCard, addPill, resolveTone } from './_shared.mjs';

/**
 * Pattern 13: Limitations, Uncertainty & Verification Status
 */
export function render(slide, data, ctx) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const bodyH = grid.bodyZone.h;
  const leftW = 4.35;

  // Left: prominent quantitative alert/gap card
  const al = p.highlightAlert || {};
  const pal = resolveTone(al.tone || 'negative', colors);
  addCard(slide, { x: grid.marginX, y: topY, w: leftW, h: bodyH, fill: colors.surface, borderColor: pal.border, borderPt: 1.25 }, tokens);
  addPill(slide, al.badge || 'Écart identifié', { x: grid.marginX + 0.28, y: topY + 0.36, w: 2.0, h: 0.32, tone: al.tone || 'negative' }, tokens);

  slide.addText(al.value || '', {
    x: grid.marginX + 0.28,
    y: topY + 0.92,
    w: leftW - 0.56,
    h: 1.05,
    fontFace: typography.fontFamily,
    fontSize: 48,
    bold: true,
    color: pal.fg,
    margin: 0,
  });

  slide.addText(al.delta || '', {
    x: grid.marginX + 0.28,
    y: topY + 2.02,
    w: leftW - 0.56,
    h: 0.42,
    fontFace: typography.fontFamily,
    fontSize: 15.5,
    bold: true,
    color: colors.textPrimary,
    margin: 0,
  });

  slide.addShape('line', {
    x: grid.marginX + 0.28,
    y: topY + 2.66,
    w: leftW - 0.56,
    h: 0,
    line: { color: colors.borderSubtle, pt: 0.75 },
  });

  slide.addText(al.targetLabel || 'Cible nominale', {
    x: grid.marginX + 0.28,
    y: topY + 2.86,
    w: leftW - 0.56,
    h: 0.26,
    fontFace: typography.fontFamily,
    fontSize: 10.5,
    bold: true,
    color: colors.textMuted,
    margin: 0,
  });

  slide.addText(al.targetValue || '', {
    x: grid.marginX + 0.28,
    y: topY + 3.16,
    w: leftW - 0.56,
    h: 0.5,
    fontFace: typography.fontFamily,
    fontSize: 24,
    bold: true,
    color: colors.accentPrimary,
    margin: 0,
  });

  if (al.detail) {
    slide.addText(al.detail, {
      x: grid.marginX + 0.28,
      y: topY + 3.84,
      w: leftW - 0.56,
      h: bodyH - 4.06,
      fontFace: typography.fontFamily,
      fontSize: 11.5,
      color: colors.textSecondary,
      margin: 0,
    });
  }

  // Right: structured limitation & verification cards
  const rx = grid.marginX + leftW + 0.26;
  const rw = grid.contentWidth - leftW - 0.26;
  const items = (p.limitations || []).slice(0, 4);
  const gap = 0.16;
  const ih = (bodyH - gap * Math.max(0, items.length - 1)) / Math.max(1, items.length);

  items.forEach((it, idx) => {
    const iy = topY + idx * (ih + gap);
    const ip = resolveTone(it.tone || 'caution', colors);
    addCard(slide, { x: rx, y: iy, w: rw, h: ih, fill: colors.surface, borderColor: colors.border }, tokens);
    slide.addShape('rect', {
      x: rx,
      y: iy + 0.14,
      w: 0.07,
      h: ih - 0.28,
      fill: { color: ip.fg },
      line: { color: ip.fg, pt: 0 },
    });
    slide.addText(it.title || '', {
      x: rx + 0.22,
      y: iy + 0.14,
      w: rw - 2.0,
      h: 0.3,
      fontFace: typography.fontFamily,
      fontSize: 12.5,
      bold: true,
      color: colors.textPrimary,
      margin: 0,
    });
    if (it.status) {
      addPill(slide, it.status, { x: rx + rw - 1.68, y: iy + 0.14, w: 1.5, h: 0.26, tone: it.tone || 'caution' }, tokens);
    }
    slide.addText(it.detail || '', {
      x: rx + 0.22,
      y: iy + 0.5,
      w: rw - 0.38,
      h: ih - 0.6,
      fontFace: typography.fontFamily,
      fontSize: 10.5,
      color: colors.textSecondary,
      margin: 0,
    });
  });
}
