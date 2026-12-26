import { addChrome, addCard, addPill, resolveTone } from './_shared.mjs';

/**
 * Pattern 15: Technical Conclusion & Prioritized Next Steps
 */
export function render(slide, data, ctx) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const hasClosing = Boolean(p.closingTakeaway);
  const colH = hasClosing ? 4.22 : grid.bodyZone.h;
  const colW = (grid.contentWidth - 0.28) / 2;

  // Left: Verified Achievements
  addCard(slide, { x: grid.marginX, y: topY, w: colW, h: colH, fill: colors.surface, borderColor: colors.border }, tokens);
  addPill(slide, p.achievementsBadge || 'Acquis du modèle', { x: grid.marginX + 0.22, y: topY + 0.2, w: 2.15, h: 0.3, tone: 'positive' }, tokens);

  const ach = (p.achievements || []).slice(0, 3);
  ach.forEach((item, idx) => {
    const iy = topY + 0.7 + idx * 1.12;
    if (idx > 0) {
      slide.addShape('line', {
        x: grid.marginX + 0.22,
        y: iy - 0.1,
        w: colW - 0.44,
        h: 0,
        line: { color: colors.borderSubtle, pt: 0.5 },
      });
    }
    slide.addText(item.title || '', {
      x: grid.marginX + 0.22,
      y: iy,
      w: colW - 0.44,
      h: 0.32,
      fontFace: typography.fontFamily,
      fontSize: 13,
      bold: true,
      color: colors.textPrimary,
      margin: 0,
    });
    slide.addText(item.detail || '', {
      x: grid.marginX + 0.22,
      y: iy + 0.36,
      w: colW - 0.44,
      h: 0.6,
      fontFace: typography.fontFamily,
      fontSize: 10.5,
      color: colors.textSecondary,
      margin: 0,
    });
  });

  // Right: Prioritized Roadmap
  const rx = grid.marginX + colW + 0.28;
  addCard(slide, { x: rx, y: topY, w: colW, h: colH, fill: colors.surface, borderColor: colors.accentPrimary }, tokens);
  addPill(slide, p.roadmapBadge || 'Feuille de route', { x: rx + 0.22, y: topY + 0.2, w: 2.15, h: 0.3, tone: 'primary' }, tokens);

  const steps = (p.roadmap || []).slice(0, 3);
  steps.forEach((st, idx) => {
    const sy = topY + 0.7 + idx * 1.12;
    const pal = resolveTone(st.tone || 'primary', colors);
    if (idx > 0) {
      slide.addShape('line', {
        x: rx + 0.22,
        y: sy - 0.1,
        w: colW - 0.44,
        h: 0,
        line: { color: colors.borderSubtle, pt: 0.5 },
      });
    }
    addPill(slide, st.step || `0${idx + 1}`, { x: rx + 0.22, y: sy + 0.04, w: 0.56, h: 0.3, tone: st.tone || 'primary' }, tokens);
    slide.addText(st.title || '', {
      x: rx + 0.9,
      y: sy,
      w: colW - 1.12,
      h: 0.34,
      fontFace: typography.fontFamily,
      fontSize: 13,
      bold: true,
      color: pal.fg,
      margin: 0,
    });
    slide.addText(st.target || '', {
      x: rx + 0.9,
      y: sy + 0.38,
      w: colW - 1.12,
      h: 0.58,
      fontFace: typography.fontFamily,
      fontSize: 10.5,
      color: colors.textSecondary,
      margin: 0,
    });
  });

  if (hasClosing) {
    const cy = topY + colH + 0.2;
    const ch = grid.bodyZone.maxY - cy;
    addCard(slide, { x: grid.marginX, y: cy, w: grid.contentWidth, h: ch, fill: colors.accentPrimaryLight, borderColor: colors.accentPrimary }, tokens);
    slide.addText(p.closingTakeaway, {
      x: grid.marginX + 0.26,
      y: cy + 0.1,
      w: grid.contentWidth - 0.52,
      h: ch - 0.2,
      fontFace: typography.fontFamily,
      fontSize: 12.5,
      bold: true,
      color: colors.textPrimary,
      align: 'center',
      valign: 'middle',
      margin: 0,
    });
  }
}
