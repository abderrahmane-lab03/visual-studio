import { addChrome, resolveTone } from './_shared.mjs';

/**
 * Pattern 18: Minimalist "Merci pour votre attention" / Q&A Closing Slide (Unnumbered / Out-of-Count)
 * Placed after the substantive Conclusion slide; excluded from footer slide pagination (hors calcul).
 */
export function render(slide, data, ctx) {
  const { tokens, meta } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  const pal = resolveTone(p.tone || 'primary', colors);

  addChrome(slide, data, ctx, { hideHeader: true, hideFooter: true });

  // Subtle centered top accent bar
  slide.addShape('roundRect', {
    x: 6.16,
    y: 2.35,
    w: 1.0,
    h: 0.08,
    rectRadius: 0.45,
    fill: { color: pal.fg },
    line: { color: pal.fg, pt: 0 },
  });

  // Main headline ("Merci pour votre attention")
  slide.addText(data.title || 'Merci pour votre attention', {
    x: grid.marginX,
    y: 2.65,
    w: grid.contentWidth,
    h: 1.15,
    fontFace: typography.fontFamily,
    fontSize: 44,
    bold: true,
    color: colors.textPrimary,
    align: 'center',
    valign: 'middle',
    margin: 0,
  });

  // Subtitle ("Questions & échanges")
  slide.addText(data.subtitle || p.subtitle || 'Questions & échanges', {
    x: grid.marginX + 1.5,
    y: 3.88,
    w: grid.contentWidth - 3.0,
    h: 0.52,
    fontFace: typography.fontFamily,
    fontSize: 18,
    color: colors.textSecondary,
    align: 'center',
    valign: 'middle',
    margin: 0,
  });

  // Subtle bottom presenter / institution signature strip
  const sigParts = [p.author || meta?.author, p.institution || meta?.institution, p.contact].filter(Boolean);
  if (sigParts.length > 0) {
    slide.addShape('line', {
      x: 4.16,
      y: 5.55,
      w: 5.0,
      h: 0,
      line: { color: colors.borderSubtle, pt: 0.75 },
    });
    slide.addText(sigParts.join('  ·  '), {
      x: grid.marginX,
      y: 5.74,
      w: grid.contentWidth,
      h: 0.4,
      fontFace: typography.fontFamily,
      fontSize: 11,
      color: colors.textMuted,
      align: 'center',
      valign: 'middle',
      margin: 0,
    });
  }
}
