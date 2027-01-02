/**
 * Visual Studio (v4.4) — Composable Art-Directed Layout Primitives (12-Column Grid)
 * Enables genuinely bespoke, non-repetitive slide compositions without boxed card fatigue.
 *
 * Exported primitives:
 *   1. fullBleedHero
 *   2. asymmetricSplit
 *   3. statementSlide
 *   4. editorialColumns
 *   5. annotatedCanvas
 *   6. horizontalFlow
 *   7. contrastBand
 *   8. compactDataStrip
 *   9. addJumpButton (solid-fill bidirectional Q&A annex jump, zero underline)
 *  10. addMorphProgressBar (discreet 2 pt top bar with !!nav_cursor Morph segment)
 */
import { addChrome, addImageFit, addImageSlot, addPill, resolveTone } from './slide-patterns/_shared.mjs';

export function colSpan(grid, startCol, spanCols) {
  const colW = (grid.contentWidth - grid.gutter * (grid.columns - 1)) / grid.columns;
  const x = grid.marginX + (startCol - 1) * (colW + grid.gutter);
  const w = spanCols * colW + (spanCols - 1) * grid.gutter;
  return { x: Number(x.toFixed(3)), w: Number(w.toFixed(3)) };
}

/**
 * 1. Full-Bleed Hero: edge-to-edge dark/accent canvas or visual with clean editorial overlay
 */
export function fullBleedHero(slide, data, ctx, opts = {}) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid, meta } = tokens;
  const W = meta.slideWidthIn;
  const H = meta.slideHeightIn;

  slide.background = { color: opts.bg || colors.canvas };

  if (opts.visualPath) {
    addImageFit(slide, opts.visualPath, { x: opts.visualX ?? 5.8, y: opts.visualY ?? 0.6, w: opts.visualW ?? 7.0, h: opts.visualH ?? 6.2 }, baseDir);
  } else if (opts.imageSlot) {
    addImageSlot(slide, opts.imageSlot, { x: opts.visualX ?? 6.2, y: opts.visualY ?? 1.2, w: opts.visualW ?? 6.4, h: opts.visualH ?? 5.0 }, tokens);
  }

  // Left vertical accent bar
  const pal = resolveTone(opts.tone || 'primary', colors);
  slide.addShape('rect', {
    x: 0,
    y: 0,
    w: 0.14,
    h: H,
    fill: { color: pal.fg },
    line: { color: pal.fg, pt: 0 },
  });

  const textW = opts.visualPath || opts.imageSlot ? 5.2 : 10.6;
  if (opts.eyebrow || data.kicker) {
    slide.addText(opts.eyebrow || data.kicker, {
      x: grid.marginX + 0.1,
      y: opts.titleY ? opts.titleY - 0.45 : 1.55,
      w: textW,
      h: 0.32,
      fontFace: typography.fontFamily,
      fontSize: 12,
      bold: true,
      color: pal.fg,
      margin: 0,
    });
  }

  slide.addText(data.title || '', {
    x: grid.marginX + 0.1,
    y: opts.titleY ?? 1.98,
    w: textW,
    h: 2.45,
    fontFace: typography.fontFamily,
    fontSize: opts.titleSize ?? 40,
    bold: true,
    color: colors.textPrimary,
    valign: 'top',
    margin: 0,
  });

  if (opts.subtitle || data.subtitle) {
    slide.addText(opts.subtitle || data.subtitle, {
      x: grid.marginX + 0.1,
      y: (opts.titleY ?? 1.98) + 2.85,
      w: textW,
      h: 0.95,
      fontFace: typography.fontFamily,
      fontSize: 14.5,
      color: colors.textSecondary,
      valign: 'top',
      margin: 0,
    });
  }

  if (Array.isArray(opts.metaItems) && opts.metaItems.length > 0) {
    slide.addShape('line', {
      x: grid.marginX + 0.1,
      y: 6.22,
      w: grid.contentWidth - 0.1,
      h: 0,
      line: { color: colors.borderSubtle, pt: 0.75 },
    });
    const cw = (grid.contentWidth - 0.1) / opts.metaItems.length;
    opts.metaItems.forEach((m, i) => {
      const mx = grid.marginX + 0.1 + i * cw;
      slide.addText(m.label || '', {
        x: mx,
        y: 6.38,
        w: cw - 0.15,
        h: 0.24,
        fontFace: typography.fontFamily,
        fontSize: 9,
        color: colors.textMuted,
        margin: 0,
      });
      slide.addText(m.value || '', {
        x: mx,
        y: 6.64,
        w: cw - 0.15,
        h: 0.34,
        fontFace: typography.fontFamily,
        fontSize: 11.5,
        bold: true,
        color: colors.textPrimary,
        margin: 0,
      });
    });
  }
}

/**
 * 2. Asymmetric Split (e.g., 65/35, 70/30, 40/60) — borderless editorial visual + narrative
 */
export function asymmetricSplit(slide, data, ctx, opts = {}) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid } = tokens;
  addChrome(slide, data, ctx);

  const ratio = opts.ratio ?? 0.64; // left fraction
  const gap = 0.36;
  const leftW = (grid.contentWidth - gap) * ratio;
  const rightW = grid.contentWidth - gap - leftW;
  const leftX = grid.marginX;
  const rightX = grid.marginX + leftW + gap;
  const y = grid.bodyZone.y + 0.08;
  const h = grid.bodyZone.h - 0.16;

  const visualSide = opts.visualSide || 'left';
  const visBox = visualSide === 'left' ? { x: leftX, y, w: leftW, h } : { x: rightX, y, w: rightW, h };
  const txtBox = visualSide === 'left' ? { x: rightX, y, w: rightW, h } : { x: leftX, y, w: leftW, h };

  if (opts.visualPath) {
    addImageFit(slide, opts.visualPath, visBox, baseDir);
  } else if (opts.imageSlot) {
    addImageSlot(slide, opts.imageSlot, visBox, tokens);
  }

  // Subtle vertical hairline separator between visual and editorial notes
  const lineX = visualSide === 'left' ? rightX - gap / 2 : leftX + leftW + gap / 2;
  slide.addShape('line', {
    x: lineX,
    y: y + 0.1,
    w: 0,
    h: h - 0.2,
    line: { color: colors.borderSubtle, pt: 0.75 },
  });

  // Borderless editorial narrative stack on the text side
  const points = opts.points || [];
  let curY = txtBox.y + 0.08;
  if (opts.leadStat) {
    const pal = resolveTone(opts.leadStat.tone || 'primary', colors);
    slide.addText(opts.leadStat.value || '', {
      x: txtBox.x,
      y: curY,
      w: txtBox.w,
      h: 0.78,
      fontFace: typography.fontFamily,
      fontSize: 40,
      bold: true,
      color: pal.fg,
      margin: 0,
    });
    slide.addText(opts.leadStat.label || '', {
      x: txtBox.x,
      y: curY + 0.78,
      w: txtBox.w,
      h: 0.42,
      fontFace: typography.fontFamily,
      fontSize: 12.5,
      bold: true,
      color: colors.textPrimary,
      margin: 0,
    });
    curY += 1.38;
  }

  const remH = txtBox.y + txtBox.h - curY;
  const stepH = points.length > 0 ? remH / points.length : 1.0;
  points.forEach((pt, idx) => {
    const py = curY + idx * stepH;
    const pal = resolveTone(pt.tone || 'primary', colors);
    if (idx > 0) {
      slide.addShape('line', {
        x: txtBox.x,
        y: py - 0.1,
        w: txtBox.w,
        h: 0,
        line: { color: colors.borderSubtle, pt: 0.75 },
      });
    }
    slide.addText(pt.title || '', {
      x: txtBox.x,
      y: py,
      w: txtBox.w,
      h: 0.32,
      fontFace: typography.fontFamily,
      fontSize: 13,
      bold: true,
      color: pal.fg,
      margin: 0,
    });
    slide.addText(pt.detail || '', {
      x: txtBox.x,
      y: py + 0.34,
      w: txtBox.w,
      h: Math.max(0.4, stepH - 0.48),
      fontFace: typography.fontFamily,
      fontSize: 11,
      color: colors.textSecondary,
      margin: 0,
    });
  });
}

/**
 * 3. Statement Slide: Dramatic giant KPI or single engineering insight taking 60% of canvas
 */
export function statementSlide(slide, data, ctx, opts = {}) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  addChrome(slide, data, ctx, { hideHeader: Boolean(opts.hideHeader) });

  const pal = resolveTone(opts.tone || 'positive', colors);
  const heroY = opts.hideHeader ? 1.18 : 1.58;

  if (opts.eyebrow) {
    slide.addText(opts.eyebrow, {
      x: grid.marginX,
      y: heroY - 0.38,
      w: grid.contentWidth,
      h: 0.3,
      fontFace: typography.fontFamily,
      fontSize: 12.5,
      bold: true,
      color: pal.fg,
      align: 'center',
      margin: 0,
    });
  }

  slide.addText(opts.statement || '', {
    x: grid.marginX,
    y: heroY,
    w: grid.contentWidth,
    h: 2.1,
    fontFace: typography.fontFamily,
    fontSize: opts.fontSize ?? 92,
    bold: true,
    color: pal.fg,
    align: 'center',
    valign: 'middle',
    margin: 0,
  });

  if (opts.substatement) {
    slide.addText(opts.substatement, {
      x: grid.marginX + 1.0,
      y: heroY + 2.12,
      w: grid.contentWidth - 2.0,
      h: 0.78,
      fontFace: typography.fontFamily,
      fontSize: 18,
      bold: true,
      color: colors.textPrimary,
      align: 'center',
      valign: 'top',
      margin: 0,
    });
  }

  // Optional 3 borderless supporting metrics along the bottom
  const metrics = (opts.metrics || []).slice(0, 3);
  if (metrics.length > 0) {
    const my = 4.78;
    slide.addShape('line', {
      x: grid.marginX + 0.5,
      y: my - 0.24,
      w: grid.contentWidth - 1.0,
      h: 0,
      line: { color: colors.borderSubtle, pt: 0.75 },
    });
    const cw = (grid.contentWidth - 1.0) / metrics.length;
    metrics.forEach((m, i) => {
      const mx = grid.marginX + 0.5 + i * cw;
      const mp = resolveTone(m.tone || 'primary', colors);
      slide.addText(m.value || '', {
        x: mx,
        y: my,
        w: cw - 0.2,
        h: 0.68,
        fontFace: typography.fontFamily,
        fontSize: 33,
        bold: true,
        color: mp.fg,
        align: 'center',
        margin: 0,
      });
      slide.addText(m.label || '', {
        x: mx,
        y: my + 0.74,
        w: cw - 0.2,
        h: 0.55,
        fontFace: typography.fontFamily,
        fontSize: 11.5,
        color: colors.textSecondary,
        align: 'center',
        margin: 0,
      });
    });
  }
}

/**
 * 4. Editorial Columns: Borderless typographic columns separated by crisp vertical hairlines (no boxed cards!)
 */
export function editorialColumns(slide, data, ctx, opts = {}) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  addChrome(slide, data, ctx);

  const cols = (opts.columns || []).slice(0, 4);
  const n = Math.max(1, cols.length);
  const gap = 0.42;
  const cw = (grid.contentWidth - gap * (n - 1)) / n;
  const hasBanner = Boolean(opts.bottomBanner);
  const y = grid.bodyZone.y + 0.22;
  const h = hasBanner ? 3.55 : grid.bodyZone.h - 0.44;

  cols.forEach((col, i) => {
    const cx = grid.marginX + i * (cw + gap);
    const pal = resolveTone(col.tone || 'primary', colors);

    if (i > 0) {
      slide.addShape('line', {
        x: cx - gap / 2,
        y: y + 0.08,
        w: 0,
        h: h - 0.16,
        line: { color: colors.borderSubtle, pt: 0.75 },
      });
    }

    if (col.index) {
      slide.addText(col.index, {
        x: cx,
        y,
        w: cw,
        h: 0.65,
        fontFace: typography.fontFamily,
        fontSize: 34,
        bold: true,
        color: pal.fg,
        margin: 0,
      });
    }

    slide.addText(col.title || '', {
      x: cx,
      y: y + 0.78,
      w: cw,
      h: 0.56,
      fontFace: typography.fontFamily,
      fontSize: 16,
      bold: true,
      color: colors.textPrimary,
      valign: 'top',
      margin: 0,
    });

    slide.addText(col.detail || '', {
      x: cx,
      y: y + 1.42,
      w: cw,
      h: h - 1.52,
      fontFace: typography.fontFamily,
      fontSize: 12,
      color: colors.textSecondary,
      valign: 'top',
      margin: 0,
    });
  });

  if (hasBanner) {
    const b = opts.bottomBanner;
    const by = y + h + 0.28;
    const bh = grid.bodyZone.maxY - by;
    const pal = resolveTone(b.tone || 'primary', colors);
    slide.addShape('roundRect', {
      x: grid.marginX,
      y: by,
      w: grid.contentWidth,
      h: bh,
      rectRadius: 0.08,
      fill: { color: colors.surfaceSubtle },
      line: { color: pal.border, pt: 0.85 },
    });
    slide.addText(b.title || '', {
      x: grid.marginX + 0.26,
      y: by + 0.14,
      w: grid.contentWidth - 0.52,
      h: 0.34,
      fontFace: typography.fontFamily,
      fontSize: 13,
      bold: true,
      color: pal.fg,
      margin: 0,
    });
    slide.addText(b.detail || '', {
      x: grid.marginX + 0.26,
      y: by + 0.5,
      w: grid.contentWidth - 0.52,
      h: bh - 0.62,
      fontFace: typography.fontFamily,
      fontSize: 11.5,
      color: colors.textPrimary,
      margin: 0,
    });
  }
}

/**
 * 5. Annotated Canvas: Large central diagram/plot with crisp floating callouts
 */
export function annotatedCanvas(slide, data, ctx, opts = {}) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid } = tokens;
  addChrome(slide, data, ctx);

  const y = grid.bodyZone.y + 0.06;
  const hasCallouts = Array.isArray(opts.callouts) && opts.callouts.length > 0;
  const visH = hasCallouts ? 3.85 : grid.bodyZone.h - 0.12;

  if (opts.visualPath) {
    addImageFit(slide, opts.visualPath, { x: grid.marginX, y, w: grid.contentWidth, h: visH }, baseDir);
  } else if (opts.imageSlot) {
    addImageSlot(slide, opts.imageSlot, { x: grid.marginX, y, w: grid.contentWidth, h: visH }, tokens);
  }

  if (hasCallouts) {
    const cy = y + visH + 0.22;
    const ch = grid.bodyZone.maxY - cy;
    const gap = 0.35;
    const cw = (grid.contentWidth - gap * (opts.callouts.length - 1)) / opts.callouts.length;
    opts.callouts.forEach((c, i) => {
      const cx = grid.marginX + i * (cw + gap);
      const pal = resolveTone(c.tone || 'primary', colors);
      slide.addShape('line', {
        x: cx,
        y: cy,
        w: cw,
        h: 0,
        line: { color: pal.fg, pt: 1.5 },
      });
      slide.addText(c.title || '', {
        x: cx,
        y: cy + 0.12,
        w: cw,
        h: 0.3,
        fontFace: typography.fontFamily,
        fontSize: 12.5,
        bold: true,
        color: pal.fg,
        margin: 0,
      });
      slide.addText(c.detail || '', {
        x: cx,
        y: cy + 0.44,
        w: cw,
        h: ch - 0.48,
        fontFace: typography.fontFamily,
        fontSize: 10.8,
        color: colors.textSecondary,
        margin: 0,
      });
    });
  }
}

/**
 * 6. Horizontal Flow: Clean unboxed horizontal process / energy chain across the slide
 */
export function horizontalFlow(slide, data, ctx, opts = {}) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  addChrome(slide, data, ctx);

  const steps = (opts.steps || []).slice(0, 5);
  const n = Math.max(1, steps.length);
  const gap = 0.36;
  const sw = (grid.contentWidth - gap * (n - 1)) / n;
  const hasBar = Boolean(opts.breakdownBar);
  const cy = grid.bodyZone.y + (hasBar ? 0.32 : 0.85);

  steps.forEach((st, i) => {
    const sx = grid.marginX + i * (sw + gap);
    const pal = resolveTone(st.tone || 'primary', colors);

    slide.addShape('ellipse', {
      x: sx,
      y: cy,
      w: 0.56,
      h: 0.56,
      fill: { color: pal.fg },
      line: { color: pal.fg, pt: 0 },
    });
    slide.addText(String(i + 1), {
      x: sx,
      y: cy,
      w: 0.56,
      h: 0.56,
      fontFace: typography.fontFamily,
      fontSize: 15,
      bold: true,
      color: 'FFFFFF',
      align: 'center',
      valign: 'middle',
      margin: 0,
    });

    if (i < n - 1) {
      slide.addShape('line', {
        x: sx + 0.68,
        y: cy + 0.28,
        w: sw + gap - 0.82,
        h: 0,
        line: { color: colors.textMuted, pt: 1.75, endArrowType: 'triangle' },
      });
    }

    slide.addText(st.title || '', {
      x: sx,
      y: cy + 0.74,
      w: sw,
      h: 0.52,
      fontFace: typography.fontFamily,
      fontSize: 15,
      bold: true,
      color: colors.textPrimary,
      margin: 0,
    });

    slide.addText(st.detail || '', {
      x: sx,
      y: cy + 1.32,
      w: sw,
      h: hasBar ? 1.15 : 1.9,
      fontFace: typography.fontFamily,
      fontSize: 11.5,
      color: colors.textSecondary,
      margin: 0,
    });
  });

  // Optional editable horizontal stacked energy/head breakdown bar filling the lower half
  if (hasBar) {
    const bar = opts.breakdownBar;
    const by = cy + 2.75;
    const bh = grid.bodyZone.maxY - by;
    slide.addShape('roundRect', {
      x: grid.marginX,
      y: by,
      w: grid.contentWidth,
      h: bh,
      rectRadius: 0.08,
      fill: { color: colors.surface },
      line: { color: colors.border, pt: 0.75 },
    });
    slide.addText(bar.title || '', {
      x: grid.marginX + 0.26,
      y: by + 0.18,
      w: grid.contentWidth - 0.52,
      h: 0.34,
      fontFace: typography.fontFamily,
      fontSize: 13,
      bold: true,
      color: colors.textPrimary,
      margin: 0,
    });

    const segs = bar.segments || [];
    const total = segs.reduce((acc, s) => acc + (s.value || 0), 0) || 1;
    const trackX = grid.marginX + 0.26;
    const trackY = by + 0.64;
    const trackW = grid.contentWidth - 0.52;
    const trackH = 0.64;
    let curX = trackX;

    segs.forEach((seg) => {
      const segW = (seg.value / total) * trackW;
      const pal = resolveTone(seg.tone || 'primary', colors);
      slide.addShape('rect', {
        x: curX,
        y: trackY,
        w: segW,
        h: trackH,
        fill: { color: pal.fg },
        line: { color: 'FFFFFF', pt: 1.0 },
      });
      slide.addText(seg.label || '', {
        x: curX + 0.06,
        y: trackY,
        w: segW - 0.12,
        h: trackH,
        fontFace: typography.fontFamily,
        fontSize: 11.5,
        bold: true,
        color: 'FFFFFF',
        align: 'center',
        valign: 'middle',
        margin: 0,
      });
      curX += segW;
    });

    if (bar.caption) {
      slide.addText(bar.caption, {
        x: trackX,
        y: trackY + trackH + 0.16,
        w: trackW,
        h: 0.34,
        fontFace: typography.fontFamily,
        fontSize: 10.5,
        color: colors.textSecondary,
        align: 'center',
        margin: 0,
      });
    }
  }
}

/**
 * 7. Contrast Band: Crisp light-tonal split (soft cool-slate left vs pure white right — zero dark backgrounds)
 */
export function contrastBand(slide, data, ctx, opts = {}) {
  const { tokens } = ctx;
  const { colors, typography, grid, meta } = tokens;
  const W = meta.slideWidthIn;
  const H = meta.slideHeightIn;
  const splitX = opts.splitX ?? W * 0.48;

  const leftBg = opts.leftBg || 'EDF2F7';
  const rightBg = opts.rightBg || 'FFFFFF';

  slide.background = { color: rightBg };
  slide.addShape('rect', {
    x: 0,
    y: 0,
    w: splitX,
    h: H,
    fill: { color: leftBg },
    line: { color: leftBg, pt: 0 },
  });
  slide.addShape('line', {
    x: splitX,
    y: 0,
    w: 0,
    h: H,
    line: { color: colors.border, pt: 0.75 },
  });

  // Left (soft tonal) panel — Baseline / Problem
  const left = opts.left || {};
  const lp = resolveTone(left.tone || 'negative', colors);
  if (left.badge) {
    addPill(slide, left.badge, { x: grid.marginX, y: 0.72, w: 2.1, h: 0.34, tone: left.tone || 'negative' }, tokens);
  }
  slide.addText(left.title || '', {
    x: grid.marginX,
    y: 1.25,
    w: splitX - grid.marginX - 0.45,
    h: 1.0,
    fontFace: typography.fontFamily,
    fontSize: 24,
    bold: true,
    color: colors.textPrimary,
    margin: 0,
  });
  (left.metrics || []).slice(0, 4).forEach((m, idx) => {
    const my = 2.55 + idx * 1.02;
    slide.addText(m.value || '', {
      x: grid.marginX,
      y: my,
      w: splitX - grid.marginX - 0.45,
      h: 0.48,
      fontFace: typography.fontFamily,
      fontSize: 26,
      bold: true,
      color: idx === 0 ? lp.fg : colors.textPrimary,
      margin: 0,
    });
    slide.addText(m.label || '', {
      x: grid.marginX,
      y: my + 0.48,
      w: splitX - grid.marginX - 0.45,
      h: 0.34,
      fontFace: typography.fontFamily,
      fontSize: 11,
      color: colors.textSecondary,
      margin: 0,
    });
  });

  // Right (pure white) panel — Optimized / Solution
  const right = opts.right || {};
  const rx = splitX + 0.55;
  const rw = W - rx - grid.marginX;
  const rp = resolveTone(right.tone || 'positive', colors);
  if (right.badge) {
    addPill(slide, right.badge, { x: rx, y: 0.72, w: 2.2, h: 0.34, tone: right.tone || 'positive' }, tokens);
  }
  slide.addText(right.title || '', {
    x: rx,
    y: 1.25,
    w: rw,
    h: 1.0,
    fontFace: typography.fontFamily,
    fontSize: 24,
    bold: true,
    color: colors.textPrimary,
    margin: 0,
  });
  (right.metrics || []).slice(0, 4).forEach((m, idx) => {
    const my = 2.55 + idx * 1.02;
    const hasDelta = Boolean(m.delta);
    slide.addText(m.value || '', {
      x: rx,
      y: my,
      w: hasDelta ? rw - 1.65 : rw,
      h: 0.48,
      fontFace: typography.fontFamily,
      fontSize: 26,
      bold: true,
      color: idx === 0 ? rp.fg : colors.textPrimary,
      margin: 0,
    });
    if (hasDelta) {
      addPill(slide, m.delta, { x: rx + rw - 1.55, y: my + 0.08, w: 1.55, h: 0.32, tone: m.deltaTone || 'positive' }, tokens);
    }
    slide.addText(m.label || '', {
      x: rx,
      y: my + 0.48,
      w: rw,
      h: 0.34,
      fontFace: typography.fontFamily,
      fontSize: 11,
      color: colors.textSecondary,
      margin: 0,
    });
  });

  if (data.footerSource) {
    slide.addText(data.footerSource, {
      x: rx,
      y: 7.02,
      w: rw,
      h: 0.28,
      fontFace: typography.fontFamily,
      fontSize: 8.5,
      color: colors.textCaption,
      align: 'right',
      margin: 0,
    });
  }
}

/**
 * 8. Compact Data Strip: Horizontal KPI strip paired with a wide analytical chart
 */
export function compactDataStrip(slide, data, ctx, opts = {}) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid } = tokens;
  addChrome(slide, data, ctx);

  const stripPos = opts.stripPosition || 'top';
  const stripH = 1.18;
  const gap = 0.24;
  const chartH = grid.bodyZone.h - stripH - gap;

  const stripY = stripPos === 'top' ? grid.bodyZone.y : grid.bodyZone.y + chartH + gap;
  const chartY = stripPos === 'top' ? grid.bodyZone.y + stripH + gap : grid.bodyZone.y;

  const stats = (opts.stats || []).slice(0, 4);
  if (stats.length > 0) {
    const cw = grid.contentWidth / stats.length;
    stats.forEach((st, i) => {
      const sx = grid.marginX + i * cw;
      const pal = resolveTone(st.tone || 'primary', colors);
      if (i > 0) {
        slide.addShape('line', {
          x: sx,
          y: stripY + 0.14,
          w: 0,
          h: stripH - 0.28,
          line: { color: colors.borderSubtle, pt: 0.75 },
        });
      }
      slide.addText(st.value || '', {
        x: sx + 0.14,
        y: stripY + 0.08,
        w: cw - 0.28,
        h: 0.56,
        fontFace: typography.fontFamily,
        fontSize: 28,
        bold: true,
        color: pal.fg,
        align: 'center',
        margin: 0,
      });
      slide.addText(st.label || '', {
        x: sx + 0.14,
        y: stripY + 0.68,
        w: cw - 0.28,
        h: 0.42,
        fontFace: typography.fontFamily,
        fontSize: 10.5,
        color: colors.textSecondary,
        align: 'center',
        margin: 0,
      });
    });
  }

  if (opts.visualPath) {
    addImageFit(slide, opts.visualPath, { x: grid.marginX, y: chartY, w: grid.contentWidth, h: chartH }, baseDir);
  } else if (opts.imageSlot) {
    addImageSlot(slide, opts.imageSlot, { x: grid.marginX, y: chartY, w: grid.contentWidth, h: chartH }, tokens);
  }
}

/**
 * 9. Solid-Fill Bidirectional Slide Jump Button (for Hidden Jury Q&A Annexes)
 * Uses a solid fill (never transparent text-only box) so clicks always register in PowerPoint Slideshow,
 * and forces underline: { style: 'none' } so PowerPoint never draws HTML-style link underlines.
 */
export function addJumpButton(slide, btn, tokens, ctx = {}) {
  const { colors, typography } = tokens;
  const pal = resolveTone(btn.tone || 'primary', colors);
  const targetSlide =
    btn.targetSlide ||
    (btn.targetId && ctx.slideIdMap ? ctx.slideIdMap[btn.targetId] : null);
  if (!targetSlide) {
    throw new Error(`addJumpButton("${btn.label}"): unresolved target slide (${btn.targetId || btn.targetSlide})`);
  }
  const x = btn.x ?? 10.65;
  const y = btn.y ?? 0.36;
  const w = btn.w ?? 2.08;
  const h = btn.h ?? 0.34;
  const fillHex = btn.solidAccent ? pal.fg : pal.bg;
  const txtHex = btn.solidAccent ? 'FFFFFF' : pal.fg;

  slide.addText(btn.label || 'Annexe Q&A →', {
    shape: 'roundRect',
    x,
    y,
    w,
    h,
    rectRadius: 0.45,
    fill: { color: fillHex },
    line: { color: pal.border, pt: 0.75 },
    fontFace: typography.fontFamily,
    fontSize: 9.5,
    bold: true,
    color: txtHex,
    underline: { style: 'none' },
    align: 'center',
    valign: 'middle',
    margin: 0,
    hyperlink: { slide: targetSlide },
    ...(btn.morphId ? { objectName: btn.morphId } : {}),
  });
}

/**
 * 10. Continuous Morph Progress Bar (!!nav_cursor)
 * Draws a discreet 2 pt (~0.028 in) top progress bar across content slides whose active segment
 * named `!!nav_cursor` glides smoothly via PowerPoint Morph according to sectionIndex (1..totalSections).
 */
export function addMorphProgressBar(slide, opts = {}, tokens = {}) {
  const colors = tokens.colors || { accentPrimary: '0071E3', borderSubtle: 'E5E5EA' };
  const slideW = tokens.meta?.slideWidthIn || 13.333;
  const trackX = opts.x ?? 0;
  const trackY = opts.y ?? 0;
  const trackW = opts.w ?? slideW;
  const barH = opts.h ?? Number((2 / 72).toFixed(4)); // 2 pt = 0.0278 in
  const totalSections = Math.max(1, Number(opts.totalSections || 5));
  const rawIdx = Number(opts.sectionIndex || 1);
  const sectionIdx = Math.min(totalSections, Math.max(1, rawIdx));
  const mode = opts.mode || 'segment'; // 'segment' (gliding cursor) | 'fill' (growing bar)
  const pal = resolveTone(opts.tone || 'primary', colors);
  const trackColor = (opts.trackColor || colors.borderSubtle || 'E5E5EA').replace(/^#/, '');
  const activeColor = (opts.activeColor || pal.fg || colors.accentPrimary || '0071E3').replace(/^#/, '');
  const morphId = opts.morphId || '!!nav_cursor';

  // Subtle background track
  slide.addShape('rect', {
    x: trackX,
    y: trackY,
    w: trackW,
    h: barH,
    fill: { color: trackColor },
    line: { color: trackColor, pt: 0 },
  });

  // Active Morph cursor segment (!!nav_cursor)
  const segW = mode === 'fill'
    ? (sectionIdx / totalSections) * trackW
    : trackW / totalSections;
  const segX = mode === 'fill'
    ? trackX
    : trackX + (sectionIdx - 1) * segW;

  slide.addShape('rect', {
    x: Number(segX.toFixed(4)),
    y: trackY,
    w: Number(segW.toFixed(4)),
    h: barH,
    fill: { color: activeColor },
    line: { color: activeColor, pt: 0 },
    objectName: morphId,
  });

  return { morphId, x: Number(segX.toFixed(4)), y: trackY, w: Number(segW.toFixed(4)), h: barH };
}

/**
 * Format chart number code with strict French locale rules when lang === 'fr':
 *   - space for thousands (# ##0) instead of English comma (#,##0)
 *   - decimal comma (0,0 / 0,00) instead of decimal point (0.0 / 0.00)
 */
export function formatChartNumberCode(fmt, lang = 'fr') {
  const raw = (fmt || '# ##0').trim();
  if (lang !== 'fr') return raw;
  // Convert English thousands '#,##0' -> '# ##0' and decimal '.' -> ','
  let out = raw.replace(/#,##0/g, '# ##0');
  out = out.replace(/(\d)\.(\d)/g, '$1,$2');
  return out;
}

/**
 * Prepare clean PptxGenJS native chart data & options enforcing Visual Studio v4.3 defaults:
 *   1. showLegendKey: false (never parasitic colored squares on data labels)
 *   2. valAxisMinVal: 0 for non-negative physical quantities (unless negative values exist)
 *   3. Stacked charts: suppress data labels for 0 or overly thin segments (< 3% of bar total)
 *   4. Strict French formatting (# ##0, 0,0) when lang === 'fr'
 *   5. Comparative dominant-bar highlight: accent only the critical bar, neutral slate-gray for others
 */
export function prepareNativeChart(cfg, box, tokens, opts = {}) {
  const { colors, typography } = tokens;
  const lang = opts.lang || cfg.lang || 'fr';
  const seriesInput = Array.isArray(cfg.series) && cfg.series.length > 0
    ? cfg.series
    : [{ name: cfg.seriesName || cfg.title || 'Valeur', labels: cfg.labels || [], values: cfg.values || [] }];

  const allVals = seriesInput.flatMap((s) => (s.values || []).map(Number).filter(Number.isFinite));
  const hasNegative = allVals.some((v) => v < 0);
  const grouping = cfg.barGrouping || 'clustered';
  const isStacked = grouping === 'stacked' || grouping === 'percentStacked';

  let baseFmt = formatChartNumberCode(cfg.valueFormat || (allVals.every((v) => Number.isInteger(v)) ? '# ##0' : '0.00'), lang);
  let dataLabelFmt = baseFmt;
  const suppressedPoints = [];

  if (isStacked && seriesInput.length > 0) {
    const catCount = Math.max(...seriesInput.map((s) => (s.values || []).length), 0);
    const barTotals = Array.from({ length: catCount }, (_, ci) =>
      seriesInput.reduce((acc, s) => acc + Math.abs(Number(s.values?.[ci] ?? 0)), 0)
    );
    const maxBarTotal = Math.max(...barTotals, 0);
    seriesInput.forEach((s, si) => {
      (s.values || []).forEach((v, ci) => {
        const tot = barTotals[ci] || 0;
        if (v === 0 || (tot > 0 && Math.abs(v) / tot < 0.03)) {
          suppressedPoints.push({ seriesIdx: si, categoryIdx: ci, value: v });
        }
      });
    });
    if (grouping === 'percentStacked') {
      dataLabelFmt = `[>=0.03]${baseFmt};;""`;
    } else if (maxBarTotal > 0) {
      const thresh = Number((maxBarTotal * 0.03).toFixed(4));
      dataLabelFmt = `[>=${thresh}]${baseFmt};;""`;
    } else {
      dataLabelFmt = `${baseFmt};-${baseFmt};""`;
    }
  }

  // Dominant bar highlighting OR custom per-bar semantic colors (v5.1 barColors[]) for single-series charts
  let chartColors = (cfg.colors || [colors.accentPrimary]).map((c) => c.replace(/^#/, ''));
  let varyColors = false;
  if (seriesInput.length === 1 && Array.isArray(cfg.barColors) && cfg.barColors.length > 0) {
    const vals = seriesInput[0].values || [];
    chartColors = vals.map((_, i) => String(cfg.barColors[i] || cfg.colors?.[0] || colors.accentPrimary).replace(/^#/, ''));
    varyColors = true;
  } else if (seriesInput.length === 1 && (cfg.highlightIndex != null || cfg.highlightDominant)) {
    const vals = seriesInput[0].values || [];
    const domIdx = cfg.highlightIndex != null
      ? Number(cfg.highlightIndex)
      : vals.reduce((best, v, i) => (v > (vals[best] ?? -Infinity) ? i : best), 0);
    const accentHex = (cfg.highlightColor || colors.accentPrimary || '0071E3').replace(/^#/, '');
    const neutralHex = (cfg.neutralColor || colors.semanticBaseline || '94A3B8').replace(/^#/, '');
    chartColors = vals.map((_, i) => (i === domIdx ? accentHex : neutralHex));
    varyColors = true;
  }

  const valAxisMinVal = cfg.minVal !== undefined
    ? cfg.minVal
    : (hasNegative ? undefined : 0);

  const chartOptions = {
    x: box.x,
    y: box.y,
    w: box.w,
    h: box.h,
    barDir: cfg.barDir || 'col',
    barGrouping: grouping,
    barGapWidthPct: cfg.barGapWidthPct ?? 65,
    chartColors,
    ...(varyColors ? { varyColors: true } : {}),
    showTitle: Boolean(cfg.title),
    title: cfg.title || '',
    titleFontFace: typography.fontFamily,
    titleFontSize: cfg.titleFontSize ?? 11,
    titleColor: colors.textPrimary,
    showLegend: cfg.showLegend ?? (seriesInput.length > 1),
    showLegendKey: false,
    showValue: cfg.showValue ?? true,
    dataLabelPosition: isStacked ? 'ctr' : (cfg.dataLabelPosition || 'outEnd'),
    dataLabelFontFace: typography.fontFamily,
    dataLabelFontSize: cfg.dataLabelFontSize ?? 9.5,
    dataLabelColor: isStacked ? 'FFFFFF' : colors.textPrimary,
    dataLabelFormatCode: dataLabelFmt,
    catAxisLabelFontFace: typography.fontFamily,
    catAxisLabelFontSize: 9,
    catAxisLabelColor: colors.textSecondary,
    catAxisLineShow: true,
    catAxisLineColor: colors.border,
    valAxisLabelFontFace: typography.fontFamily,
    valAxisLabelFontSize: 9,
    valAxisLabelColor: colors.textMuted,
    valAxisLabelFormatCode: formatChartNumberCode(cfg.axisFormat || '# ##0', lang),
    ...(valAxisMinVal !== undefined ? { valAxisMinVal } : {}),
    ...(cfg.maxVal !== undefined ? { valAxisMaxVal: cfg.maxVal } : {}),
    valAxisTitle: cfg.yAxisTitle || '',
    showValAxisTitle: Boolean(cfg.yAxisTitle),
    valAxisTitleFontFace: typography.fontFamily,
    valAxisTitleFontSize: 9,
    valAxisTitleColor: colors.textSecondary,
    valGridLine: { color: colors.chartGrid, size: 0.5 },
    catGridLine: { style: 'none' },
    plotArea: { border: { pt: 0, color: colors.surface } },
  };

  return {
    type: cfg.type || 'bar',
    data: seriesInput,
    options: chartOptions,
    suppressedPoints,
  };
}

/**
 * 11. Clean Native PowerPoint Chart primitive (enforces v5.1 visual, barColors[] & locale-proof French comma rules)
 */
export function addNativeChart(slide, cfg, box, tokens, opts = {}) {
  const prepared = prepareNativeChart(cfg, box, tokens, opts);
  slide.addChart(prepared.type, prepared.data, prepared.options);

  // v5.1: Register chart for locale-proof French decimal comma + semantic per-bar OOXML polish in build-deck.mjs
  const registry = opts.chartRegistry || tokens?._chartRegistry;
  if (Array.isArray(registry)) {
    const lang = opts.lang || cfg.lang || 'fr';
    const grouping = cfg.barGrouping || 'clustered';
    const isStacked = grouping === 'stacked' || grouping === 'percentStacked';
    registry.push({
      type: prepared.type,
      lang,
      isStacked,
      showValue: cfg.showValue ?? true,
      frenchLabels: cfg.frenchLabels ?? (lang === 'fr' && !isStacked && prepared.type === 'bar'),
      valueFormat: cfg.valueFormat || '',
      values: prepared.data?.[0]?.values || [],
      singleSeries: prepared.data?.length === 1,
      barColors: prepared.options.varyColors ? prepared.options.chartColors : null,
      labelColors: Array.isArray(cfg.labelColors) ? cfg.labelColors.map((c) => String(c).replace(/^#/, '')) : null,
      labelBold: Array.isArray(cfg.labelBold) ? cfg.labelBold : null,
      fontSizePt: cfg.dataLabelFontSize ?? 9.5,
      fontFamily: tokens?.typography?.fontFamily || 'Segoe UI',
      textColor: (tokens?.colors?.textPrimary || '1D1D1F').replace(/^#/, ''),
      dataLabelPosition: prepared.options.dataLabelPosition || 'outEnd',
    });
  }
  return prepared;
}

export const PRIMITIVES = {
  colSpan,
  fullBleedHero,
  asymmetricSplit,
  statementSlide,
  editorialColumns,
  annotatedCanvas,
  horizontalFlow,
  contrastBand,
  compactDataStrip,
  addJumpButton,
  addMorphProgressBar,
  formatChartNumberCode,
  prepareNativeChart,
  addNativeChart,
};
