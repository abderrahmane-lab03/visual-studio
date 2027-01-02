import { addChrome, resolveTone } from './_shared.mjs';

/**
 * Pattern 18: Minimalist "Merci pour votre attention" / Q&A Closing Slide (v5.0, Unnumbered / Out-of-Count)
 * Placed after the substantive Conclusion slide; excluded from footer slide pagination (hors calcul).
 * Optionally supports centered Morph-linked Q&A annex pills (props.annexPills[]) carrying !!annex_1..N.
 */
export function render(slide, data, ctx) {
  const { tokens, meta, primitives } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  const pal = resolveTone(p.tone || 'primary', colors);

  addChrome(slide, data, ctx, { hideHeader: true, hideFooter: true });

  const hasPills = Array.isArray(p.annexPills) && p.annexPills.length > 0;
  const shiftUp = hasPills ? 0.35 : 0;

  // Subtle centered top accent bar
  slide.addShape('roundRect', {
    x: 6.16,
    y: 2.35 - shiftUp,
    w: 1.0,
    h: 0.08,
    rectRadius: 0.45,
    fill: { color: pal.fg },
    line: { color: pal.fg, pt: 0 },
  });

  // Main headline ("Merci pour votre attention")
  slide.addText(data.title || 'Merci pour votre attention', {
    x: grid.marginX,
    y: 2.65 - shiftUp,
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
    y: 3.88 - shiftUp,
    w: grid.contentWidth - 3.0,
    h: 0.52,
    fontFace: typography.fontFamily,
    fontSize: 18,
    color: colors.textSecondary,
    align: 'center',
    valign: 'middle',
    margin: 0,
  });

  // Optional centered row of Morph-linked Q&A annex jump pills (carrying !!annex_1..N)
  if (hasPills && primitives?.addJumpButton) {
    const pills = p.annexPills.slice(0, 4);
    const pillW = 2.05;
    const pillH = 0.36;
    const gap = 0.22;
    const totalW = pills.length * pillW + (pills.length - 1) * gap;
    const startX = (tokens.meta.slideWidthIn - totalW) / 2;
    const py = 4.66 - shiftUp;

    pills.forEach((ap, idx) => {
      primitives.addJumpButton(
        slide,
        {
          label: ap.label || `Annexe A${idx + 1}`,
          targetSlide: ap.targetSlide,
          targetId: ap.targetId,
          tone: ap.tone || (idx === 0 ? 'primary' : idx === 1 ? 'teal' : 'caution'),
          morphId: ap.morphId || `!!annex_${idx + 1}`,
          x: Number((startX + idx * (pillW + gap)).toFixed(3)),
          y: py,
          w: pillW,
          h: pillH,
        },
        tokens,
        ctx
      );
    });
  }

  // Subtle bottom presenter / institution signature strip (v5.1 supports meta.presenters[] cleanly)
  const resolvedAuthor = p.author
    || (Array.isArray(meta?.presenters) && meta.presenters.length > 0 ? meta.presenters.join(' & ') : meta?.author);
  const sigParts = [resolvedAuthor, p.institution || meta?.institution, p.contact].filter(Boolean);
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
