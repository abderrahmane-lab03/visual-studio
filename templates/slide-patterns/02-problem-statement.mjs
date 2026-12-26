import { addChrome, addCard, addPill, resolveTone } from './_shared.mjs';

/**
 * Pattern 02: Problem Statement & Engineering Motivation
 */
export function render(slide, data, ctx) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  // Left hero tension card
  const leftW = 4.2;
  const topY = grid.bodyZone.y;
  const bodyH = 4.15;
  addCard(slide, { x: grid.marginX, y: topY, w: leftW, h: bodyH, fill: colors.surface, borderColor: colors.border }, tokens);

  const hm = p.headlineMetric || {};
  const pal = resolveTone(hm.tone || 'negative', colors);
  addPill(slide, hm.badge || 'Enjeu clé', { x: grid.marginX + 0.22, y: topY + 0.24, w: 1.75, h: 0.3, tone: hm.tone || 'negative' }, tokens);

  slide.addText(hm.value || '', {
    x: grid.marginX + 0.22,
    y: topY + 0.72,
    w: leftW - 0.44,
    h: 1.05,
    fontFace: typography.fontFamily,
    fontSize: 44,
    bold: true,
    color: pal.fg,
    margin: 0,
  });

  slide.addText(hm.label || '', {
    x: grid.marginX + 0.22,
    y: topY + 1.85,
    w: leftW - 0.44,
    h: 0.7,
    fontFace: typography.fontFamily,
    fontSize: 14,
    bold: true,
    color: colors.textPrimary,
    margin: 0,
  });

  if (hm.context) {
    slide.addText(hm.context, {
      x: grid.marginX + 0.22,
      y: topY + 2.65,
      w: leftW - 0.44,
      h: 1.25,
      fontFace: typography.fontFamily,
      fontSize: 11,
      color: colors.textSecondary,
      margin: 0,
    });
  }

  // Right stack of 3 challenge cards
  const rightX = grid.marginX + leftW + 0.28;
  const rightW = grid.contentWidth - leftW - 0.28;
  const cards = (p.challengeCards || []).slice(0, 3);
  const gap = 0.18;
  const cardH = (bodyH - gap * Math.max(0, cards.length - 1)) / Math.max(1, cards.length);

  cards.forEach((c, idx) => {
    const cy = topY + idx * (cardH + gap);
    addCard(slide, { x: rightX, y: cy, w: rightW, h: cardH, fill: colors.surface, borderColor: colors.border }, tokens);
    const cp = resolveTone(c.tone || 'primary', colors);
    slide.addShape('rect', {
      x: rightX,
      y: cy + 0.14,
      w: 0.07,
      h: cardH - 0.28,
      fill: { color: cp.fg },
      line: { color: cp.fg, pt: 0 },
    });
    slide.addText(c.title || '', {
      x: rightX + 0.24,
      y: cy + 0.16,
      w: rightW - 0.42,
      h: 0.34,
      fontFace: typography.fontFamily,
      fontSize: 13.5,
      bold: true,
      color: colors.textPrimary,
      margin: 0,
    });
    slide.addText(c.detail || '', {
      x: rightX + 0.24,
      y: cy + 0.54,
      w: rightW - 0.42,
      h: cardH - 0.64,
      fontFace: typography.fontFamily,
      fontSize: 11,
      color: colors.textSecondary,
      margin: 0,
    });
  });

  // Bottom objective banner
  if (p.objectiveBanner) {
    const banY = topY + bodyH + 0.22;
    const banH = grid.bodyZone.maxY - banY;
    addCard(slide, { x: grid.marginX, y: banY, w: grid.contentWidth, h: banH, fill: colors.accentPrimaryLight, borderColor: colors.accentPrimary }, tokens);
    slide.addText(p.objectiveBanner, {
      x: grid.marginX + 0.24,
      y: banY + 0.12,
      w: grid.contentWidth - 0.48,
      h: banH - 0.24,
      fontFace: typography.fontFamily,
      fontSize: 12.5,
      bold: true,
      color: colors.textPrimary,
      valign: 'middle',
      margin: 0,
    });
  }
}
