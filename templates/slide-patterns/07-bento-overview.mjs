import { addChrome, addCard, addKpiCard, addImageFit, addImageSlot, addPill, resolveTone } from './_shared.mjs';

/**
 * Pattern 07: Bento-Grid Technical Overview
 * Supports layouts:
 *  - 'kpi-visual' (left 2x3 KPI cards + right vector/CAD profile visual)
 *  - 'grid-2x3'   (6 balanced technical bento cards)
 *  - 'regimes-3'  (3 equal-width operating-state columns)
 */
export function render(slide, data, ctx) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  const layout = p.layout || 'kpi-visual';
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const bodyH = grid.bodyZone.h;

  if (layout === 'kpi-visual') {
    const leftW = 6.75;
    const cards = (p.cards || []).slice(0, 6);
    const cols = 2;
    const rows = 3;
    const gapX = 0.2;
    const gapY = 0.2;
    const cw = (leftW - gapX) / cols;
    const ch = (bodyH - gapY * (rows - 1)) / rows;

    cards.forEach((item, idx) => {
      const r = Math.floor(idx / cols);
      const c = idx % cols;
      addKpiCard(
        slide,
        item,
        { x: grid.marginX + c * (cw + gapX), y: topY + r * (ch + gapY), w: cw, h: ch },
        tokens
      );
    });

    const rx = grid.marginX + leftW + 0.24;
    const rw = grid.contentWidth - leftW - 0.24;
    addCard(slide, { x: rx, y: topY, w: rw, h: bodyH, fill: colors.surface, borderColor: colors.border }, tokens);
    if (p.visualPath) {
      addImageFit(slide, p.visualPath, { x: rx + 0.16, y: topY + 0.18, w: rw - 0.32, h: bodyH - 0.68 }, baseDir);
    } else if (p.imageSlot) {
      addImageSlot(slide, p.imageSlot, { x: rx + 0.16, y: topY + 0.18, w: rw - 0.32, h: bodyH - 0.68 }, tokens);
    }
    if (p.visualCaption) {
      slide.addText(p.visualCaption, {
        x: rx + 0.18,
        y: topY + bodyH - 0.42,
        w: rw - 0.36,
        h: 0.3,
        fontFace: typography.fontFamily,
        fontSize: 9.5,
        italic: true,
        color: colors.textMuted,
        align: 'center',
        margin: 0,
      });
    }
  } else if (layout === 'regimes-3') {
    const cards = (p.cards || []).slice(0, 3);
    const gap = 0.24;
    const cw = (grid.contentWidth - gap * 2) / 3;
    cards.forEach((c, idx) => {
      const cx = grid.marginX + idx * (cw + gap);
      const pal = resolveTone(c.tone || 'primary', colors);
      addCard(slide, { x: cx, y: topY, w: cw, h: bodyH, fill: colors.surface, borderColor: colors.border }, tokens);
      addPill(slide, c.badge || '', { x: cx + 0.22, y: topY + 0.24, w: 1.8, h: 0.32, tone: c.tone || 'primary' }, tokens);
      slide.addText(c.value || '', {
        x: cx + 0.22,
        y: topY + 0.78,
        w: cw - 0.44,
        h: 0.7,
        fontFace: typography.fontFamily,
        fontSize: 28,
        bold: true,
        color: pal.fg,
        margin: 0,
      });
      slide.addText(c.label || '', {
        x: cx + 0.22,
        y: topY + 1.56,
        w: cw - 0.44,
        h: 0.4,
        fontFace: typography.fontFamily,
        fontSize: 14,
        bold: true,
        color: colors.textPrimary,
        margin: 0,
      });
      slide.addText(c.sublabel || '', {
        x: cx + 0.22,
        y: topY + 2.05,
        w: cw - 0.44,
        h: bodyH - 2.25,
        fontFace: typography.fontFamily,
        fontSize: 11.5,
        color: colors.textSecondary,
        margin: 0,
      });
    });
  } else {
    // grid-2x3
    const cards = (p.cards || []).slice(0, 6);
    const cols = 3;
    const rows = 2;
    const gapX = 0.22;
    const gapY = 0.22;
    const cw = (grid.contentWidth - gapX * (cols - 1)) / cols;
    const ch = (bodyH - gapY * (rows - 1)) / rows;
    cards.forEach((item, idx) => {
      const r = Math.floor(idx / cols);
      const c = idx % cols;
      addKpiCard(slide, item, { x: grid.marginX + c * (cw + gapX), y: topY + r * (ch + gapY), w: cw, h: ch }, tokens);
    });
  }
}
