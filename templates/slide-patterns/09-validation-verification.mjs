import { addChrome, addCard, addImageFit, addImageSlot, addPill, addKpiCard } from './_shared.mjs';

/**
 * Pattern 09: Model Validation & Numerical Verification
 */
export function render(slide, data, ctx) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const bodyH = grid.bodyZone.h;
  const leftW = 7.7;

  // Left: validation plot / comparison visual
  addCard(slide, { x: grid.marginX, y: topY, w: leftW, h: bodyH, fill: colors.surface, borderColor: colors.border }, tokens);
  if (p.visualPath) {
    addImageFit(slide, p.visualPath, { x: grid.marginX + 0.16, y: topY + 0.16, w: leftW - 0.32, h: bodyH - 0.56 }, baseDir);
  } else if (p.imageSlot) {
    addImageSlot(slide, p.imageSlot, { x: grid.marginX + 0.16, y: topY + 0.16, w: leftW - 0.32, h: bodyH - 0.56 }, tokens);
  }
  if (p.caption) {
    slide.addText(p.caption, {
      x: grid.marginX + 0.16,
      y: topY + bodyH - 0.36,
      w: leftW - 0.32,
      h: 0.26,
      fontFace: typography.fontFamily,
      fontSize: 9.5,
      italic: true,
      color: colors.textMuted,
      align: 'center',
      margin: 0,
    });
  }

  // Right: verdict badge + error KPIs + notes
  const rx = grid.marginX + leftW + 0.24;
  const rw = grid.contentWidth - leftW - 0.24;
  let curY = topY;

  if (p.verdictBadge) {
    addPill(slide, p.verdictBadge.text || 'Validé', { x: rx, y: curY, w: rw, h: 0.38, tone: p.verdictBadge.tone || 'positive' }, tokens);
    curY += 0.5;
  }

  const metrics = (p.errorMetrics || []).slice(0, 2);
  metrics.forEach((m) => {
    addKpiCard(slide, m, { x: rx, y: curY, w: rw, h: 1.38 }, tokens);
    curY += 1.54;
  });

  const remH = grid.bodyZone.maxY - curY;
  if (remH > 0.8 && Array.isArray(p.notesList)) {
    addCard(slide, { x: rx, y: curY, w: rw, h: remH, fill: colors.surface, borderColor: colors.border }, tokens);
    slide.addText(p.notesTitle || 'Points de vérification', {
      x: rx + 0.18,
      y: curY + 0.12,
      w: rw - 0.36,
      h: 0.28,
      fontFace: typography.fontFamily,
      fontSize: 11.5,
      bold: true,
      color: colors.textPrimary,
      margin: 0,
    });
    const textRuns = p.notesList.map((t) => ({ text: `• ${t}`, options: { breakLine: true } }));
    slide.addText(textRuns, {
      x: rx + 0.18,
      y: curY + 0.44,
      w: rw - 0.36,
      h: remH - 0.54,
      fontFace: typography.fontFamily,
      fontSize: 10,
      color: colors.textSecondary,
      valign: 'top',
      margin: 0,
    });
  }
}
