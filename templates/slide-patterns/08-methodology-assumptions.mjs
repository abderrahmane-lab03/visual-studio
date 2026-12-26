import { addChrome, addCard, addImageFit, addImageSlot, addPill, resolveTone } from './_shared.mjs';

/**
 * Pattern 08: Simulation Methodology & Model Assumptions
 * Top zone: Clean visual/editable block architecture; Bottom zone: Structured assumption cards.
 */
export function render(slide, data, ctx) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const diagH = 3.42;

  // Architecture card
  addCard(slide, { x: grid.marginX, y: topY, w: grid.contentWidth, h: diagH, fill: colors.surface, borderColor: colors.border }, tokens);

  if (p.visualPath) {
    addImageFit(slide, p.visualPath, { x: grid.marginX + 0.16, y: topY + 0.14, w: grid.contentWidth - 0.32, h: diagH - 0.28 }, baseDir);
  } else if (p.imageSlot) {
    addImageSlot(slide, p.imageSlot, { x: grid.marginX + 0.16, y: topY + 0.14, w: grid.contentWidth - 0.32, h: diagH - 0.28 }, tokens);
  } else if (Array.isArray(p.blocks)) {
    renderFlowBlocks(slide, p.blocks, p.feedbackLoops || [], { x: grid.marginX + 0.24, y: topY + 0.22, w: grid.contentWidth - 0.48, h: diagH - 0.44 }, tokens);
  }

  // Bottom assumptions row (up to 4 cards)
  const assumptions = (p.assumptions || []).slice(0, 4);
  if (assumptions.length > 0) {
    const ay = topY + diagH + 0.22;
    const ah = grid.bodyZone.maxY - ay;
    const gap = 0.2;
    const aw = (grid.contentWidth - gap * (assumptions.length - 1)) / assumptions.length;

    assumptions.forEach((a, idx) => {
      const ax = grid.marginX + idx * (aw + gap);
      const pal = resolveTone(a.tone || 'primary', colors);
      addCard(slide, { x: ax, y: ay, w: aw, h: ah, fill: colors.surface, borderColor: colors.border }, tokens);
      if (a.tag) {
        addPill(slide, a.tag, { x: ax + 0.16, y: ay + 0.14, w: 1.35, h: 0.26, tone: a.tone || 'primary' }, tokens);
      }
      slide.addText(a.title || '', {
        x: ax + 0.18,
        y: ay + 0.52,
        w: aw - 0.36,
        h: 0.34,
        fontFace: typography.fontFamily,
        fontSize: 12.5,
        bold: true,
        color: colors.textPrimary,
        margin: 0,
      });
      slide.addText(a.detail || '', {
        x: ax + 0.18,
        y: ay + 0.9,
        w: aw - 0.36,
        h: ah - 1.02,
        fontFace: typography.fontFamily,
        fontSize: 10.5,
        color: colors.textSecondary,
        margin: 0,
      });
    });
  }
}

function renderFlowBlocks(slide, blocks, loops, box, tokens) {
  const { colors, typography } = tokens;
  const n = blocks.length;
  const gap = 0.32;
  const bw = (box.w - gap * (n - 1)) / n;
  const bh = 1.16;
  const by = box.y + 0.04;

  const centers = [];
  blocks.forEach((b, idx) => {
    const bx = box.x + idx * (bw + gap);
    const pal = resolveTone(b.tone || 'primary', colors);
    centers.push({ x: bx + bw / 2, y: by + bh, rightX: bx + bw, leftX: bx, midY: by + bh / 2 });

    slide.addShape('roundRect', {
      x: bx,
      y: by,
      w: bw,
      h: bh,
      rectRadius: 0.08,
      fill: { color: b.emphasis ? pal.bg : colors.canvas },
      line: { color: pal.border, pt: b.emphasis ? 1.5 : 1.0 },
    });
    slide.addText(b.title || '', {
      x: bx + 0.1,
      y: by + 0.12,
      w: bw - 0.2,
      h: 0.46,
      fontFace: typography.fontFamily,
      fontSize: 11,
      bold: true,
      color: b.emphasis ? pal.fg : colors.textPrimary,
      align: 'center',
      valign: 'middle',
      margin: 0,
    });
    slide.addText(b.sub || '', {
      x: bx + 0.1,
      y: by + 0.62,
      w: bw - 0.2,
      h: 0.52,
      fontFace: typography.fontFamily,
      fontSize: 9,
      color: colors.textSecondary,
      align: 'center',
      valign: 'top',
      margin: 0,
    });

    if (idx < n - 1) {
      slide.addShape('line', {
        x: bx + bw + 0.03,
        y: by + bh / 2,
        w: gap - 0.06,
        h: 0,
        line: { color: colors.textMuted, pt: 1.4, endArrowType: 'triangle' },
      });
    }
  });

  // Render control feedback loop cards cleanly below main chain, wired to their exact physical targets!
  loops.forEach((lp, idx) => {
    const pal = resolveTone(lp.tone || 'teal', colors);
    const target = centers[lp.targetIndex] || centers[1];
    const source = centers[lp.sourceIndex] || centers[n - 1];
    const ctrlW = 2.65;
    const ctrlH = 0.72;
    const ctrlX = Math.max(box.x, Math.min(box.x + box.w - ctrlW, target.x - ctrlW / 2));
    const ctrlY = by + bh + 0.4;

    slide.addShape('roundRect', {
      x: ctrlX,
      y: ctrlY,
      w: ctrlW,
      h: ctrlH,
      rectRadius: 0.08,
      fill: { color: pal.bg },
      line: { color: pal.border, pt: 1.25 },
    });
    slide.addText(lp.title || '', {
      x: ctrlX + 0.1,
      y: ctrlY + 0.08,
      w: ctrlW - 0.2,
      h: 0.3,
      fontFace: typography.fontFamily,
      fontSize: 10.5,
      bold: true,
      color: pal.fg,
      align: 'center',
      margin: 0,
    });
    slide.addText(lp.sub || '', {
      x: ctrlX + 0.1,
      y: ctrlY + 0.38,
      w: ctrlW - 0.2,
      h: 0.32,
      fontFace: typography.fontFamily,
      fontSize: 8.8,
      color: colors.textSecondary,
      align: 'center',
      margin: 0,
    });

    // Vertical upward arrow from controller into exact target block
    slide.addShape('line', {
      x: target.x,
      y: by + bh + 0.03,
      w: 0.01,
      h: ctrlY - (by + bh) - 0.06,
      flipV: true,
      line: { color: pal.fg, pt: 1.5, endArrowType: 'triangle' },
    });

    // Feedback bus from outputs back to controller (kept cleanly inside card)
    const busY = ctrlY + ctrlH + 0.14 + idx * 0.09;
    slide.addShape('line', {
      x: source.x,
      y: by + bh + 0.03,
      w: 0.01,
      h: busY - (by + bh) - 0.03,
      line: { color: colors.border, pt: 1.0, dashType: 'dash' },
    });
    const minX = Math.min(target.x, source.x);
    const maxX = Math.max(target.x, source.x);
    slide.addShape('line', {
      x: minX,
      y: busY,
      w: Math.max(0.01, maxX - minX),
      h: 0.01,
      line: { color: colors.border, pt: 1.0, dashType: 'dash' },
    });
    slide.addShape('line', {
      x: target.x,
      y: ctrlY + ctrlH + 0.02,
      w: 0.01,
      h: busY - (ctrlY + ctrlH) - 0.02,
      flipV: true,
      line: { color: colors.border, pt: 1.0, dashType: 'dash', endArrowType: 'triangle' },
    });
  });
}
