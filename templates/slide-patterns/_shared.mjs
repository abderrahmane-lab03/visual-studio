import fs from 'node:fs';
import path from 'node:path';

export function padNum(n) {
  return String(n).padStart(2, '0');
}

export function resolveTone(tone, colors) {
  const map = {
    primary: { fg: colors.accentPrimary, bg: colors.accentPrimaryLight, border: colors.accentPrimary },
    teal: { fg: colors.accentTeal, bg: colors.accentTealLight, border: colors.accentTeal },
    positive: { fg: colors.semanticPositive, bg: colors.semanticPositiveLight, border: colors.semanticPositive },
    negative: { fg: colors.semanticNegative, bg: colors.semanticNegativeLight, border: colors.semanticNegative },
    caution: { fg: colors.semanticCaution, bg: colors.semanticCautionLight, border: colors.semanticCaution },
    baseline: { fg: colors.semanticBaseline, bg: colors.semanticBaselineLight, border: colors.border },
  };
  return map[tone] || map.primary;
}

export function getImageDimensions(filePath) {
  const buf = fs.readFileSync(filePath);
  if (buf.length >= 24 && buf.toString('ascii', 1, 4) === 'PNG') {
    return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
  }
  if (buf.length >= 10 && (buf.toString('ascii', 0, 6) === 'GIF89a' || buf.toString('ascii', 0, 6) === 'GIF87a')) {
    return { width: buf.readUInt16LE(6), height: buf.readUInt16LE(8) };
  }
  return null;
}

export const getPngDimensions = getImageDimensions;

export function resolveAssetPath(relPath, baseDir) {
  if (!relPath) return null;
  if (path.isAbsolute(relPath)) return relPath;
  return path.resolve(baseDir, relPath);
}

/**
 * Places an image centered inside box (x, y, w, h) while preserving its exact native aspect ratio.
 */
export function addImageFit(slide, relPath, box, baseDir, opts = {}) {
  const fullPath = resolveAssetPath(relPath, baseDir);
  if (!fullPath || !fs.existsSync(fullPath)) {
    throw new Error(`Missing image asset: ${relPath} (resolved: ${fullPath})`);
  }
  let drawX = box.x;
  let drawY = box.y;
  let drawW = box.w;
  let drawH = box.h;
  const dims = getImageDimensions(fullPath);
  if (dims && dims.width > 0 && dims.height > 0) {
    const imgRatio = dims.width / dims.height;
    const boxRatio = box.w / box.h;
    if (imgRatio > boxRatio) {
      drawW = box.w;
      drawH = box.w / imgRatio;
      drawY = box.y + (box.h - drawH) / 2;
    } else {
      drawH = box.h;
      drawW = box.h * imgRatio;
      drawX = box.x + (box.w - drawW) / 2;
    }
  }
  const imgOpts = {
    path: fullPath,
    x: Number(drawX.toFixed(3)),
    y: Number(drawY.toFixed(3)),
    w: Number(drawW.toFixed(3)),
    h: Number(drawH.toFixed(3)),
  };
  if (opts.objectName) {
    imgOpts.objectName = opts.objectName;
  }
  slide.addImage(imgOpts);
}

/**
 * Renders a clean, editable reserved image frame when a real photo, CAD render,
 * or authentic screenshot is better sourced by the user instead of generated.
 */
export function addImageSlot(slide, slot, box, tokens) {
  const { colors, typography } = tokens;
  const s = typeof slot === 'string' ? { title: slot } : (slot || {});

  slide.addShape('roundRect', {
    x: box.x,
    y: box.y,
    w: box.w,
    h: box.h,
    rectRadius: 0.08,
    fill: { color: colors.surfaceSubtle || colors.canvas },
    line: { color: colors.accentPrimary, pt: 1.25, dashType: 'dash' },
  });

  const badgeW = Math.min(2.4, Math.max(1.6, box.w - 0.4));
  const midY = box.y + box.h / 2;

  addPill(
    slide,
    s.badge || 'Image à insérer',
    { x: box.x + (box.w - badgeW) / 2, y: midY - 0.72, w: badgeW, h: 0.3, tone: 'primary' },
    tokens
  );

  slide.addText(s.title || 'Emplacement réservé pour image réelle / CAO', {
    x: box.x + 0.22,
    y: midY - 0.3,
    w: box.w - 0.44,
    h: 0.62,
    fontFace: typography.fontFamily,
    fontSize: 12,
    bold: true,
    color: colors.textPrimary,
    align: 'center',
    valign: 'middle',
    margin: 0,
  });

  const hintParts = [];
  if (s.searchHint) hintParts.push(`Recherche : ${s.searchHint}`);
  if (s.ratio) hintParts.push(`Format conseillé : ${s.ratio}`);
  if (hintParts.length > 0) {
    slide.addText(hintParts.join(' · '), {
      x: box.x + 0.22,
      y: midY + 0.36,
      w: box.w - 0.44,
      h: 0.46,
      fontFace: typography.fontFamily,
      fontSize: 9.5,
      italic: true,
      color: colors.textMuted,
      align: 'center',
      valign: 'top',
      margin: 0,
    });
  }
}

export function addChrome(slide, data, ctx, opts = {}) {
  const { tokens, slideIndex, totalSlides } = ctx;
  const { colors, typography, grid } = tokens;
  const bg = opts.background || colors.canvas;
  slide.background = { color: bg };

  if (!opts.hideHeader) {
    if (data.kicker) {
      slide.addText(data.kicker, {
        x: grid.marginX,
        y: grid.headerZone.kickerY,
        w: grid.contentWidth - 1.2,
        h: grid.headerZone.kickerH,
        fontFace: typography.fontFamily,
        fontSize: 10.5,
        bold: true,
        color: colors.accentPrimary,
        valign: 'middle',
        margin: 0,
      });
    }

    slide.addText(data.title || '', {
      x: grid.marginX,
      y: grid.headerZone.titleY,
      w: grid.contentWidth,
      h: grid.headerZone.titleH,
      fontFace: typography.fontFamily,
      fontSize: typography.sizesPt.slideTitle,
      bold: true,
      color: colors.textPrimary,
      valign: 'top',
      margin: 0,
    });

    slide.addShape('line', {
      x: grid.marginX,
      y: grid.headerZone.dividerY,
      w: grid.contentWidth,
      h: 0,
      line: { color: colors.borderSubtle, pt: 0.75 },
    });
  }

  if (!opts.hideFooter) {
    slide.addShape('line', {
      x: grid.marginX,
      y: grid.footerZone.lineY,
      w: grid.contentWidth,
      h: 0,
      line: { color: colors.borderSubtle, pt: 0.5 },
    });

    const sourceText = data.footerSource || '';
    if (sourceText) {
      slide.addText(sourceText, {
        x: grid.marginX,
        y: grid.footerZone.y,
        w: grid.contentWidth - 1.1,
        h: grid.footerZone.h,
        fontFace: typography.fontFamily,
        fontSize: typography.sizesPt.footer,
        color: colors.textCaption,
        valign: 'middle',
        margin: 0,
      });
    }

    const isHidden = Boolean(data.hidden);
    const isUnnumbered = Boolean(data.unnumbered || data.pattern === '18-thank-you');
    const numLabel = isHidden
      ? 'Annexe Q&A'
      : isUnnumbered
        ? ''
        : `${padNum(ctx.visibleSlideIndex || slideIndex)} / ${padNum(ctx.visibleTotalSlides || totalSlides)}`;
    if (numLabel) {
      slide.addText(numLabel, {
        x: grid.marginX + grid.contentWidth - 1.25,
        y: grid.footerZone.y,
        w: 1.25,
        h: grid.footerZone.h,
        fontFace: typography.fontFamily,
        fontSize: typography.sizesPt.footer,
        bold: true,
        color: colors.textMuted,
        align: 'right',
        valign: 'middle',
        margin: 0,
      });
    }
  }
}

export function addCard(slide, { x, y, w, h, fill, borderColor, borderPt }, tokens) {
  const { colors, surfaces } = tokens;
  slide.addShape('roundRect', {
    x,
    y,
    w,
    h,
    rectRadius: 0.08,
    fill: { color: fill || colors.surface },
    line: { color: borderColor || colors.border, pt: borderPt ?? surfaces.cardBorderPt },
  });
}

export function addPill(slide, text, { x, y, w, h, tone = 'primary' }, tokens) {
  const { colors, typography } = tokens;
  const pal = resolveTone(tone, colors);
  slide.addShape('roundRect', {
    x,
    y,
    w,
    h,
    rectRadius: 0.45,
    fill: { color: pal.bg },
    line: { color: pal.border, pt: 0.5 },
  });
  slide.addText(text, {
    x,
    y,
    w,
    h,
    fontFace: typography.fontFamily,
    fontSize: typography.sizesPt.badge,
    bold: true,
    color: pal.fg,
    align: 'center',
    valign: 'middle',
    margin: 0,
  });
}

export function addKpiCard(slide, item, box, tokens) {
  const { colors, typography } = tokens;
  const pal = resolveTone(item.tone || 'primary', colors);
  addCard(slide, { ...box, fill: colors.surface, borderColor: colors.border }, tokens);

  const hasSub = Boolean(item.sublabel);
  const blockH = hasSub ? 1.18 : 0.86;
  const startY = box.y + Math.max(0.14, (box.h - blockH) / 2);

  // Subtle top accent bar
  slide.addShape('rect', {
    x: box.x + 0.2,
    y: startY,
    w: 0.46,
    h: 0.05,
    fill: { color: pal.fg },
    line: { color: pal.fg, pt: 0 },
  });
  slide.addText(item.value || '', {
    x: box.x + 0.2,
    y: startY + 0.12,
    w: box.w - 0.4,
    h: 0.48,
    fontFace: typography.fontFamily,
    fontSize: item.fontSize || 27,
    bold: true,
    color: item.valueColor || pal.fg,
    valign: 'middle',
    margin: 0,
  });
  slide.addText(item.label || '', {
    x: box.x + 0.2,
    y: startY + 0.62,
    w: box.w - 0.4,
    h: 0.26,
    fontFace: typography.fontFamily,
    fontSize: 11.5,
    bold: true,
    color: colors.textPrimary,
    valign: 'middle',
    margin: 0,
  });
  if (hasSub) {
    slide.addText(item.sublabel, {
      x: box.x + 0.2,
      y: startY + 0.9,
      w: box.w - 0.4,
      h: 0.28,
      fontFace: typography.fontFamily,
      fontSize: 10,
      color: colors.textMuted,
      valign: 'top',
      margin: 0,
    });
  }
}
