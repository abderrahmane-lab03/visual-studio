import { addChrome, addCard, addPill, resolveTone } from './_shared.mjs';

/**
 * Pattern 14: Prioritized Engineering Recommendations
 */
export function render(slide, data, ctx) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const bodyH = grid.bodyZone.h;
  const actions = (p.actions || []).slice(0, 4);
  const gap = 0.18;
  const rowH = (bodyH - gap * Math.max(0, actions.length - 1)) / Math.max(1, actions.length);

  actions.forEach((a, idx) => {
    const ry = topY + idx * (rowH + gap);
    const pal = resolveTone(a.tone || 'primary', colors);
    addCard(slide, { x: grid.marginX, y: ry, w: grid.contentWidth, h: rowH, fill: colors.surface, borderColor: colors.border }, tokens);

    addPill(slide, a.priority || `P${idx + 1}`, { x: grid.marginX + 0.2, y: ry + (rowH - 0.34) / 2, w: 0.9, h: 0.34, tone: a.tone || 'primary' }, tokens);

    slide.addText(a.title || '', {
      x: grid.marginX + 1.28,
      y: ry + 0.16,
      w: 6.4,
      h: 0.34,
      fontFace: typography.fontFamily,
      fontSize: 13.5,
      bold: true,
      color: colors.textPrimary,
      margin: 0,
    });

    slide.addText(a.detail || '', {
      x: grid.marginX + 1.28,
      y: ry + 0.54,
      w: 6.4,
      h: rowH - 0.66,
      fontFace: typography.fontFamily,
      fontSize: 10.5,
      color: colors.textSecondary,
      margin: 0,
    });

    // Right quantified impact pill
    slide.addText(a.impact || '', {
      x: grid.marginX + 7.9,
      y: ry + 0.18,
      w: 2.35,
      h: rowH - 0.36,
      fontFace: typography.fontFamily,
      fontSize: 12,
      bold: true,
      color: pal.fg,
      align: 'center',
      valign: 'middle',
      margin: 0,
    });

    slide.addText(a.horizon || '', {
      x: grid.marginX + 10.35,
      y: ry + 0.18,
      w: 1.5,
      h: rowH - 0.36,
      fontFace: typography.fontFamily,
      fontSize: 10.5,
      color: colors.textMuted,
      align: 'right',
      valign: 'middle',
      margin: 0,
    });
  });
}
