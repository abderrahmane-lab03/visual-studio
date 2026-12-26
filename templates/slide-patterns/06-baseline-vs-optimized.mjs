import { addChrome, addCard, addPill, resolveTone } from './_shared.mjs';

/**
 * Pattern 06: Baseline vs. Optimized Configuration (Clean Visual Comparison)
 */
export function render(slide, data, ctx) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const hasBanner = Boolean(p.deltaSummary);
  const colH = hasBanner ? 4.28 : grid.bodyZone.h;
  const colW = (grid.contentWidth - 0.32) / 2;

  const panels = [
    { data: p.baseline || {}, x: grid.marginX, tone: 'baseline', badge: 'Référence' },
    { data: p.optimized || {}, x: grid.marginX + colW + 0.32, tone: 'positive', badge: 'Optimisé' },
  ];

  panels.forEach((panel) => {
    const pal = resolveTone(panel.data.tone || panel.tone, colors);
    addCard(slide, { x: panel.x, y: topY, w: colW, h: colH, fill: colors.surface, borderColor: panel.tone === 'positive' ? pal.border : colors.border }, tokens);
    addPill(slide, panel.data.badge || panel.badge, { x: panel.x + 0.22, y: topY + 0.2, w: 1.5, h: 0.3, tone: panel.data.tone || panel.tone }, tokens);
    slide.addText(panel.data.title || '', {
      x: panel.x + 0.22,
      y: topY + 0.58,
      w: colW - 0.44,
      h: 0.42,
      fontFace: typography.fontFamily,
      fontSize: 16,
      bold: true,
      color: colors.textPrimary,
      margin: 0,
    });

    const metrics = (panel.data.metrics || []).slice(0, 4);
    const rowH = 0.72;
    metrics.forEach((m, idx) => {
      const ry = topY + 1.15 + idx * rowH;
      if (idx > 0) {
        slide.addShape('line', {
          x: panel.x + 0.22,
          y: ry - 0.06,
          w: colW - 0.44,
          h: 0,
          line: { color: colors.borderSubtle, pt: 0.5 },
        });
      }
      slide.addText(m.label || '', {
        x: panel.x + 0.22,
        y: ry + 0.04,
        w: colW * 0.54,
        h: 0.48,
        fontFace: typography.fontFamily,
        fontSize: 11.5,
        color: colors.textSecondary,
        valign: 'middle',
        margin: 0,
      });
      slide.addText(m.value || '', {
        x: panel.x + colW * 0.56,
        y: ry + 0.04,
        w: colW * 0.44 - 0.22,
        h: 0.48,
        fontFace: typography.fontFamily,
        fontSize: 15,
        bold: true,
        color: panel.tone === 'positive' ? pal.fg : colors.textPrimary,
        align: 'right',
        valign: 'middle',
        margin: 0,
      });
    });
  });

  if (hasBanner) {
    const by = topY + colH + 0.2;
    const bh = grid.bodyZone.maxY - by;
    addCard(slide, { x: grid.marginX, y: by, w: grid.contentWidth, h: bh, fill: colors.semanticPositiveLight, borderColor: colors.semanticPositive }, tokens);
    slide.addText(p.deltaSummary, {
      x: grid.marginX + 0.24,
      y: by + 0.1,
      w: grid.contentWidth - 0.48,
      h: bh - 0.2,
      fontFace: typography.fontFamily,
      fontSize: 13,
      bold: true,
      color: colors.semanticPositive,
      align: 'center',
      valign: 'middle',
      margin: 0,
    });
  }
}
