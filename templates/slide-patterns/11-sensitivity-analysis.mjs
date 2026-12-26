import { addChrome, addCard, addImageFit, addImageSlot, addPill, resolveTone } from './_shared.mjs';

/**
 * Pattern 11: Sensitivity Analysis & Parametric Comparison
 */
export function render(slide, data, ctx) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const bodyH = grid.bodyZone.h;
  const chartW = 8.15;

  // Left: parametric Matplotlib plot
  addCard(slide, { x: grid.marginX, y: topY, w: chartW, h: bodyH, fill: colors.surface, borderColor: colors.border }, tokens);
  if (p.visualPath) {
    addImageFit(slide, p.visualPath, { x: grid.marginX + 0.14, y: topY + 0.14, w: chartW - 0.28, h: bodyH - 0.28 }, baseDir);
  } else if (p.imageSlot) {
    addImageSlot(slide, p.imageSlot, { x: grid.marginX + 0.14, y: topY + 0.14, w: chartW - 0.28, h: bodyH - 0.28 }, tokens);
  }

  // Right: equation card (optional) + stacked sensitivity callouts
  const rx = grid.marginX + chartW + 0.24;
  const rw = grid.contentWidth - chartW - 0.24;
  let curY = topY;

  if (p.equationRuns || p.equationText || p.equationImagePath) {
    const eqH = 1.28;
    addCard(slide, { x: rx, y: curY, w: rw, h: eqH, fill: colors.surface, borderColor: colors.border }, tokens);
    if (p.equationTitle) {
      slide.addText(p.equationTitle, {
        x: rx + 0.16,
        y: curY + 0.1,
        w: rw - 0.32,
        h: 0.24,
        fontFace: typography.fontFamily,
        fontSize: 9.5,
        bold: true,
        color: colors.textMuted,
        margin: 0,
      });
    }
    if (Array.isArray(p.equationRuns) && p.equationRuns.length > 0) {
      const styledRuns = p.equationRuns.map((r) => ({
        text: r.text || '',
        options: {
          fontFace: typography.mathFont,
          fontSize: r.fontSize || 22,
          italic: r.italic ?? false,
          subscript: Boolean(r.sub),
          superscript: Boolean(r.sup),
          color: r.color || colors.textPrimary,
        },
      }));
      slide.addText(styledRuns, {
        x: rx + 0.16,
        y: curY + 0.38,
        w: rw - 0.32,
        h: 0.78,
        align: 'center',
        valign: 'middle',
        margin: 0,
      });
    } else if (p.equationText) {
      slide.addText(p.equationText, {
        x: rx + 0.16,
        y: curY + 0.38,
        w: rw - 0.32,
        h: 0.78,
        fontFace: typography.mathFont,
        fontSize: 21,
        color: colors.textPrimary,
        align: 'center',
        valign: 'middle',
        margin: 0,
      });
    } else if (p.equationImagePath) {
      addImageFit(slide, p.equationImagePath, { x: rx + 0.2, y: curY + 0.36, w: rw - 0.4, h: 0.8 }, baseDir);
    }
    curY += eqH + 0.18;
  }

  const callouts = (p.callouts || []).slice(0, 3);
  if (callouts.length > 0) {
    const remH = grid.bodyZone.maxY - curY;
    const gap = 0.16;
    const ch = (remH - gap * (callouts.length - 1)) / callouts.length;
    callouts.forEach((c, idx) => {
      const cy = curY + idx * (ch + gap);
      const pal = resolveTone(c.tone || 'primary', colors);
      addCard(slide, { x: rx, y: cy, w: rw, h: ch, fill: colors.surface, borderColor: colors.border }, tokens);
      if (c.badge) {
        addPill(slide, c.badge, { x: rx + 0.16, y: cy + 0.12, w: 1.55, h: 0.26, tone: c.tone || 'primary' }, tokens);
      }
      slide.addText(c.title || '', {
        x: rx + 0.16,
        y: cy + (c.badge ? 0.44 : 0.14),
        w: rw - 0.32,
        h: 0.3,
        fontFace: typography.fontFamily,
        fontSize: 12,
        bold: true,
        color: pal.fg,
        margin: 0,
      });
      slide.addText(c.detail || '', {
        x: rx + 0.16,
        y: cy + (c.badge ? 0.76 : 0.48),
        w: rw - 0.32,
        h: ch - (c.badge ? 0.84 : 0.56),
        fontFace: typography.fontFamily,
        fontSize: 10,
        color: colors.textSecondary,
        margin: 0,
      });
    });
  }
}
