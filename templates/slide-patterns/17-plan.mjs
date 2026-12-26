import { addChrome, addCard, addPill, resolveTone, padNum } from './_shared.mjs';

/**
 * Pattern 17: Mandatory Slide 2 — Plan / Presentation Agenda
 * Renders strictly sequential numbered section cards (01, 02, 03, ...) in a clean Apple Keynote grid.
 */
export function render(slide, data, ctx) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const items = (p.sections || []).slice(0, 6);
  const count = items.length || 1;
  const cols = count <= 4 ? 2 : 3;
  const rows = Math.ceil(count / cols);

  const topY = grid.bodyZone.y + 0.22;
  const bodyH = grid.bodyZone.h - 0.44;
  const gapX = 0.26;
  const gapY = 0.28;
  const cardW = (grid.contentWidth - gapX * (cols - 1)) / cols;
  const cardH = (bodyH - gapY * (rows - 1)) / rows;

  items.forEach((sec, idx) => {
    const r = Math.floor(idx / cols);
    const c = idx % cols;
    const cx = grid.marginX + c * (cardW + gapX);
    const cy = topY + r * (cardH + gapY);
    const pal = resolveTone(sec.tone || 'primary', colors);

    addCard(slide, { x: cx, y: cy, w: cardW, h: cardH, fill: colors.surface, borderColor: colors.border }, tokens);

    // Subtle top accent bar
    slide.addShape('rect', {
      x: cx + 0.24,
      y: cy + 0.18,
      w: 0.52,
      h: 0.05,
      fill: { color: pal.fg },
      line: { color: pal.fg, pt: 0 },
    });

    // Strictly sequential number badge (01, 02, 03...)
    addPill(slide, padNum(idx + 1), { x: cx + 0.24, y: cy + 0.34, w: 0.58, h: 0.32, tone: sec.tone || 'primary' }, tokens);

    if (sec.slidesHint) {
      slide.addText(sec.slidesHint, {
        x: cx + 0.92,
        y: cy + 0.34,
        w: cardW - 1.16,
        h: 0.32,
        fontFace: typography.fontFamily,
        fontSize: 10,
        color: colors.textCaption,
        align: 'right',
        valign: 'middle',
        margin: 0,
      });
    }

    slide.addText(sec.title || '', {
      x: cx + 0.24,
      y: cy + 0.82,
      w: cardW - 0.48,
      h: 0.54,
      fontFace: typography.fontFamily,
      fontSize: 15.5,
      bold: true,
      color: colors.textPrimary,
      valign: 'middle',
      margin: 0,
    });

    if (sec.detail) {
      slide.addText(sec.detail, {
        x: cx + 0.24,
        y: cy + 1.42,
        w: cardW - 0.48,
        h: Math.max(0.45, cardH - 1.6),
        fontFace: typography.fontFamily,
        fontSize: 11,
        color: colors.textSecondary,
        valign: 'top',
        margin: 0,
      });
    }
  });
}
