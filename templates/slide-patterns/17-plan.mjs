import { addChrome, addCard, addPill, resolveTone, padNum } from './_shared.mjs';

/**
 * Pattern 17: Mandatory Slide 2 — Plan / Presentation Agenda (v5.0)
 * Supports two clean Apple Keynote layouts:
 *   - 'timeline' (default for 3-4 axes): horizontal connected roadmap (01 › 02 › 03 › 04)
 *     with circular numbered badges, horizontal connector rail, crisp cards & optional framingNote.
 *   - 'grid' (auto for 1-2 or 5-6 axes, or explicit props.layout === 'grid'): 2- or 3-column Keynote grid.
 */
export function render(slide, data, ctx) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const items = (p.sections || []).slice(0, 6);
  const count = items.length;
  if (count === 0) return;

  const layoutMode = p.layout || (count >= 3 && count <= 4 ? 'timeline' : 'grid');

  if (layoutMode === 'timeline') {
    const hasFraming = Boolean(p.framingNote);
    const gap = 0.28;
    const cardW = (grid.contentWidth - gap * (count - 1)) / count;
    const railY = grid.bodyZone.y + 0.56;
    const cardY = grid.bodyZone.y + 0.2;
    const cardH = hasFraming ? 3.92 : 4.45;

    // Continuous subtle horizontal connector rail linking badges 01 -> N
    const firstCenterX = grid.marginX + cardW / 2;
    const lastCenterX = grid.marginX + (count - 1) * (cardW + gap) + cardW / 2;
    if (count > 1) {
      slide.addShape('line', {
        x: firstCenterX,
        y: railY + 0.26,
        w: lastCenterX - firstCenterX,
        h: 0,
        line: { color: colors.border, pt: 1.5 },
      });
    }

    items.forEach((sec, idx) => {
      const cx = grid.marginX + idx * (cardW + gap);
      const pal = resolveTone(sec.tone || 'primary', colors);

      addCard(slide, { x: cx, y: cardY, w: cardW, h: cardH, fill: colors.surface, borderColor: colors.border }, tokens);

      // Subtle inset top bar (strictly inside rounded corners — zero corner overhang)
      slide.addShape('rect', {
        x: cx + 0.24,
        y: cardY + 0.16,
        w: 0.48,
        h: 0.045,
        fill: { color: pal.fg },
        line: { color: pal.fg, pt: 0 },
      });

      // Numbered circular step badge
      const badgeSize = 0.54;
      const bx = cx + (cardW - badgeSize) / 2;
      const by = railY;
      slide.addShape('ellipse', {
        x: bx,
        y: by,
        w: badgeSize,
        h: badgeSize,
        fill: { color: pal.fg },
        line: { color: 'FFFFFF', pt: 1.5 },
      });
      slide.addText(padNum(idx + 1), {
        x: bx,
        y: by,
        w: badgeSize,
        h: badgeSize,
        fontFace: typography.fontFamily,
        fontSize: 13.5,
        bold: true,
        color: 'FFFFFF',
        align: 'center',
        valign: 'middle',
        margin: 0,
      });

      // Crisp chevron connector › between adjacent cards
      if (idx < count - 1) {
        slide.addText('›', {
          x: cx + cardW,
          y: by - 0.04,
          w: gap,
          h: badgeSize + 0.08,
          fontFace: typography.fontFamily,
          fontSize: 22,
          bold: true,
          color: colors.textMuted,
          align: 'center',
          valign: 'middle',
          margin: 0,
        });
      }

      if (sec.slidesHint) {
        slide.addText(sec.slidesHint, {
          x: cx + 0.18,
          y: by + 0.66,
          w: cardW - 0.36,
          h: 0.24,
          fontFace: typography.fontFamily,
          fontSize: 9.5,
          bold: true,
          color: pal.fg,
          align: 'center',
          valign: 'middle',
          margin: 0,
        });
      }

      const titleY = sec.slidesHint ? by + 0.96 : by + 0.78;
      slide.addText(sec.title || '', {
        x: cx + 0.2,
        y: titleY,
        w: cardW - 0.4,
        h: 0.66,
        fontFace: typography.fontFamily,
        fontSize: 14.5,
        bold: true,
        color: colors.textPrimary,
        align: 'center',
        valign: 'middle',
        margin: 0,
      });

      if (sec.detail) {
        slide.addText(sec.detail, {
          x: cx + 0.2,
          y: titleY + 0.74,
          w: cardW - 0.4,
          h: Math.max(0.6, cardY + cardH - (titleY + 0.88)),
          fontFace: typography.fontFamily,
          fontSize: 10.8,
          color: colors.textSecondary,
          align: 'center',
          valign: 'top',
          margin: 0,
        });
      }
    });

    if (hasFraming) {
      const fy = cardY + cardH + 0.24;
      const fh = Math.max(0.54, grid.bodyZone.maxY - fy - 0.06);
      addCard(slide, { x: grid.marginX, y: fy, w: grid.contentWidth, h: fh, fill: colors.accentPrimaryLight, borderColor: colors.accentPrimary, borderPt: 0.75 }, tokens);
      slide.addText(p.framingNote, {
        x: grid.marginX + 0.24,
        y: fy + 0.06,
        w: grid.contentWidth - 0.48,
        h: fh - 0.12,
        fontFace: typography.fontFamily,
        fontSize: 11.5,
        bold: true,
        color: colors.textPrimary,
        align: 'center',
        valign: 'middle',
        margin: 0,
      });
    }
    return;
  }

  // Grid layout (5-6 axes or explicit layout: 'grid')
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

    slide.addShape('rect', {
      x: cx + 0.24,
      y: cy + 0.18,
      w: 0.52,
      h: 0.05,
      fill: { color: pal.fg },
      line: { color: pal.fg, pt: 0 },
    });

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
