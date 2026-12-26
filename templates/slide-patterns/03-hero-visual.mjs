import { addChrome, addCard, addImageFit, addImageSlot, addPill, resolveTone } from './_shared.mjs';

/**
 * Pattern 03: Hero CAD, FEA, Simulink, or System Architecture Visual
 * Supports either an image visualPath OR editable native diagram nodes + structured side legend / bottom regime strip.
 */
export function render(slide, data, ctx) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const hasBottomCards = Array.isArray(p.bottomCards) && p.bottomCards.length > 0;
  const hasSideLegend = Array.isArray(p.sideLegend) && p.sideLegend.length > 0;

  const mainH = hasBottomCards ? 3.42 : grid.bodyZone.h;
  const mainW = hasSideLegend ? 8.15 : grid.contentWidth;

  // Main visual container
  addCard(slide, { x: grid.marginX, y: topY, w: mainW, h: mainH, fill: colors.surface, borderColor: colors.border }, tokens);

  if (p.visualPath) {
    const captionH = p.caption ? 0.32 : 0;
    addImageFit(
      slide,
      p.visualPath,
      { x: grid.marginX + 0.16, y: topY + 0.14, w: mainW - 0.32, h: mainH - 0.28 - captionH },
      baseDir
    );
    if (p.caption) {
      slide.addText(p.caption, {
        x: grid.marginX + 0.18,
        y: topY + mainH - 0.34,
        w: mainW - 0.36,
        h: 0.26,
        fontFace: typography.fontFamily,
        fontSize: 9.5,
        italic: true,
        color: colors.textMuted,
        align: 'center',
        margin: 0,
      });
    }
  } else if (p.imageSlot) {
    addImageSlot(slide, p.imageSlot, { x: grid.marginX + 0.16, y: topY + 0.14, w: mainW - 0.32, h: mainH - 0.28 }, tokens);
  } else if (p.editableDiagram) {
    // Editable PowerPoint block diagram (e.g., DFIG architecture)
    renderEditableBlockDiagram(slide, p.editableDiagram, { x: grid.marginX + 0.18, y: topY + 0.16, w: mainW - 0.36, h: mainH - 0.32 }, tokens);
  }

  // Optional side legend cards
  if (hasSideLegend) {
    const sx = grid.marginX + mainW + 0.24;
    const sw = grid.contentWidth - mainW - 0.24;
    const gap = 0.16;
    const ch = (mainH - gap * (p.sideLegend.length - 1)) / p.sideLegend.length;
    p.sideLegend.forEach((item, idx) => {
      const cy = topY + idx * (ch + gap);
      const pal = resolveTone(item.tone || 'primary', colors);
      addCard(slide, { x: sx, y: cy, w: sw, h: ch, fill: colors.surface, borderColor: colors.border }, tokens);
      slide.addText(item.title || '', {
        x: sx + 0.18,
        y: cy + 0.12,
        w: sw - 0.36,
        h: 0.28,
        fontFace: typography.fontFamily,
        fontSize: 12,
        bold: true,
        color: pal.fg,
        margin: 0,
      });
      slide.addText(item.detail || '', {
        x: sx + 0.18,
        y: cy + 0.42,
        w: sw - 0.36,
        h: ch - 0.52,
        fontFace: typography.fontFamily,
        fontSize: 10.5,
        color: colors.textSecondary,
        margin: 0,
      });
    });
  }

  // Optional bottom 3-regime cards (e.g., DFIG slip regimes)
  if (hasBottomCards) {
    const by = topY + mainH + 0.22;
    const bh = grid.bodyZone.maxY - by;
    const gap = 0.22;
    const cw = (grid.contentWidth - gap * (p.bottomCards.length - 1)) / p.bottomCards.length;

    p.bottomCards.forEach((card, idx) => {
      const cx = grid.marginX + idx * (cw + gap);
      const pal = resolveTone(card.tone || 'primary', colors);
      addCard(slide, { x: cx, y: by, w: cw, h: bh, fill: colors.surface, borderColor: colors.border }, tokens);
      addPill(slide, card.badge || '', { x: cx + 0.18, y: by + 0.16, w: 1.55, h: 0.28, tone: card.tone || 'primary' }, tokens);
      if (card.condition) {
        slide.addText(card.condition, {
          x: cx + 1.82,
          y: by + 0.16,
          w: cw - 1.98,
          h: 0.28,
          fontFace: typography.fontFamily,
          fontSize: 10.5,
          bold: true,
          color: pal.fg,
          align: 'right',
          valign: 'middle',
          margin: 0,
        });
      }
      slide.addText(card.title || '', {
        x: cx + 0.2,
        y: by + 0.54,
        w: cw - 0.4,
        h: 0.34,
        fontFace: typography.fontFamily,
        fontSize: 13.5,
        bold: true,
        color: colors.textPrimary,
        margin: 0,
      });
      slide.addText(card.detail || '', {
        x: cx + 0.2,
        y: by + 0.92,
        w: cw - 0.4,
        h: bh - 1.04,
        fontFace: typography.fontFamily,
        fontSize: 10.8,
        color: colors.textSecondary,
        margin: 0,
      });
    });
  }
}

function renderEditableBlockDiagram(slide, diagram, box, tokens) {
  const { colors, typography } = tokens;
  const nodes = diagram.nodes || [];
  const connectors = diagram.connectors || [];
  // Draw nodes on normalized [0..1] x [0..1] grid inside box
  nodes.forEach((n) => {
    const pal = resolveTone(n.tone || 'primary', colors);
    const nx = box.x + n.x * box.w;
    const ny = box.y + n.y * box.h;
    const nw = n.w * box.w;
    const nh = n.h * box.h;
    slide.addShape('roundRect', {
      x: nx,
      y: ny,
      w: nw,
      h: nh,
      rectRadius: 0.1,
      fill: { color: n.filled ? pal.bg : colors.surface },
      line: { color: pal.border, pt: n.emphasis ? 1.5 : 1.0 },
    });
    slide.addText(n.title || '', {
      x: nx + 0.08,
      y: ny + 0.08,
      w: nw - 0.16,
      h: nh * 0.48,
      fontFace: typography.fontFamily,
      fontSize: 11,
      bold: true,
      color: n.emphasis ? pal.fg : colors.textPrimary,
      align: 'center',
      valign: 'middle',
      margin: 0,
    });
    if (n.sub) {
      slide.addText(n.sub, {
        x: nx + 0.08,
        y: ny + nh * 0.5,
        w: nw - 0.16,
        h: nh * 0.42,
        fontFace: typography.fontFamily,
        fontSize: 9,
        color: colors.textSecondary,
        align: 'center',
        valign: 'top',
        margin: 0,
      });
    }
  });

  connectors.forEach((c) => {
    const pal = resolveTone(c.tone || 'baseline', colors);
    const x1 = box.x + c.x1 * box.w;
    const y1 = box.y + c.y1 * box.h;
    const x2 = box.x + c.x2 * box.w;
    const y2 = box.y + c.y2 * box.h;
    const dx = x2 - x1;
    const dy = y2 - y1;
    slide.addShape('line', {
      x: Math.min(x1, x2),
      y: Math.min(y1, y2),
      w: Math.max(0.01, Math.abs(dx)),
      h: Math.max(0.01, Math.abs(dy)),
      flipH: dx < 0,
      flipV: dy < 0,
      line: {
        color: pal.fg,
        pt: 1.25,
        dashType: c.dashed ? 'dash' : 'solid',
        endArrowType: 'triangle',
        beginArrowType: c.bidirectional ? 'triangle' : 'none',
      },
    });
    if (c.label) {
      const lx = box.x + (c.lx ?? (c.x1 + c.x2) / 2) * box.w - 0.75;
      const ly = box.y + (c.ly ?? (c.y1 + c.y2) / 2) * box.h - 0.14;
      slide.addText(c.label, {
        x: lx,
        y: ly,
        w: 1.5,
        h: 0.24,
        fontFace: typography.fontFamily,
        fontSize: 8.5,
        bold: true,
        color: pal.fg,
        align: 'center',
        valign: 'middle',
        margin: 0,
      });
    }
  });
}
