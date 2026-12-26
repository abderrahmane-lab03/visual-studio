import { addChrome, addCard, addImageFit, addPill, resolveTone } from './_shared.mjs';

/**
 * Pattern 05: Governing Equations with Structured Variable Definitions & Numerical Check
 */
export function render(slide, data, ctx) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const eqs = (p.equations || []).slice(0, 2);
  const eqAreaH = 1.92;
  const gap = 0.24;
  const eqW = (grid.contentWidth - gap * Math.max(0, eqs.length - 1)) / Math.max(1, eqs.length);

  eqs.forEach((eq, i) => {
    const ex = grid.marginX + i * (eqW + gap);
    addCard(slide, { x: ex, y: topY, w: eqW, h: eqAreaH, fill: colors.surface, borderColor: colors.border }, tokens);
    slide.addText(eq.title || '', {
      x: ex + 0.22,
      y: topY + 0.16,
      w: eqW - 1.6,
      h: 0.3,
      fontFace: typography.fontFamily,
      fontSize: 12,
      bold: true,
      color: colors.textSecondary,
      margin: 0,
    });
    if (eq.tag) {
      addPill(slide, eq.tag, { x: ex + eqW - 1.35, y: topY + 0.15, w: 1.15, h: 0.28, tone: eq.tone || 'primary' }, tokens);
    }

    if (Array.isArray(eq.runs) && eq.runs.length > 0) {
      const styledRuns = eq.runs.map((r) => ({
        text: r.text || '',
        options: {
          fontFace: typography.mathFont,
          fontSize: r.fontSize || 24,
          bold: Boolean(r.bold),
          italic: r.italic ?? false,
          subscript: Boolean(r.sub),
          superscript: Boolean(r.sup),
          color: r.color || (eq.tone === 'primary' ? colors.accentPrimary : colors.textPrimary),
        },
      }));
      slide.addText(styledRuns, {
        x: ex + 0.22,
        y: topY + 0.52,
        w: eqW - 0.44,
        h: 0.96,
        align: 'center',
        valign: 'middle',
        margin: 0,
      });
    } else if (eq.text || eq.fallbackText) {
      slide.addText(eq.text || eq.fallbackText, {
        x: ex + 0.22,
        y: topY + 0.52,
        w: eqW - 0.44,
        h: 0.96,
        fontFace: typography.mathFont,
        fontSize: 24,
        bold: false,
        color: eq.tone === 'primary' ? colors.accentPrimary : colors.textPrimary,
        align: 'center',
        valign: 'middle',
        margin: 0,
      });
    } else if (eq.imagePath) {
      addImageFit(slide, eq.imagePath, { x: ex + 0.25, y: topY + 0.5, w: eqW - 0.5, h: 1.0 }, baseDir);
    }

    if (eq.note) {
      slide.addText(eq.note, {
        x: ex + 0.22,
        y: topY + eqAreaH - 0.38,
        w: eqW - 0.44,
        h: 0.28,
        fontFace: typography.fontFamily,
        fontSize: 9.5,
        color: colors.textMuted,
        align: 'center',
        margin: 0,
      });
    }
  });

  // Lower zone: Left = Structured variable table; Right = Numerical verification card
  const lowY = topY + eqAreaH + 0.22;
  const lowH = grid.bodyZone.maxY - lowY;
  const hasCheck = Boolean(p.numericalCheck);
  const leftW = hasCheck ? 7.65 : grid.contentWidth;

  addCard(slide, { x: grid.marginX, y: lowY, w: leftW, h: lowH, fill: colors.surface, borderColor: colors.border }, tokens);
  slide.addText(p.variablesTitle || 'Grandeurs physiques et unités SI', {
    x: grid.marginX + 0.22,
    y: lowY + 0.14,
    w: leftW - 0.44,
    h: 0.3,
    fontFace: typography.fontFamily,
    fontSize: 12.5,
    bold: true,
    color: colors.textPrimary,
    margin: 0,
  });

  const vars = p.variables || [];
  if (vars.length > 0) {
    const rows = [
      [
        { text: 'Symbole', options: { bold: true, color: colors.textPrimary, fill: { color: colors.canvas }, align: 'center', valign: 'middle' } },
        { text: 'Grandeur', options: { bold: true, color: colors.textPrimary, fill: { color: colors.canvas }, align: 'center', valign: 'middle' } },
        { text: 'Unité SI', options: { bold: true, color: colors.textPrimary, fill: { color: colors.canvas }, align: 'center', valign: 'middle' } },
        { text: 'Valeur nominale', options: { bold: true, color: colors.textPrimary, fill: { color: colors.canvas }, align: 'center', valign: 'middle' } },
      ],
      ...vars.map((v) => {
        const hi = Boolean(v.highlight);
        const rowFill = hi ? colors.accentPrimaryLight : colors.surface;
        return [
          { text: v.symbol || '', options: { bold: true, color: colors.accentPrimary, fill: { color: hi ? colors.accentPrimaryLight : colors.surfaceSubtle }, align: 'center', valign: 'middle' } },
          { text: v.name || '', options: { bold: hi, color: colors.textPrimary, fill: { color: rowFill }, align: 'center', valign: 'middle' } },
          { text: v.unit || '', options: { color: colors.textSecondary, fill: { color: rowFill }, align: 'center', valign: 'middle' } },
          { text: v.value || '', options: { bold: true, color: hi ? colors.accentPrimary : colors.textPrimary, fill: { color: hi ? colors.accentPrimaryLight : colors.surfaceSubtle }, align: 'center', valign: 'middle' } },
        ];
      }),
    ];

    slide.addTable(rows, {
      x: grid.marginX + 0.2,
      y: lowY + 0.5,
      w: leftW - 0.4,
      h: lowH - 0.64,
      colW: [1.1, 3.05, 1.25, leftW - 0.4 - 5.4],
      fontFace: typography.fontFamily,
      fontSize: typography.sizesPt.tableCell,
      border: { type: 'solid', color: colors.borderSubtle, pt: 0.5 },
      align: 'center',
      valign: 'middle',
      margin: [0.04, 0.08, 0.04, 0.08],
    });
  }

  if (hasCheck) {
    const nc = p.numericalCheck;
    const rx = grid.marginX + leftW + 0.24;
    const rw = grid.contentWidth - leftW - 0.24;
    const pal = resolveTone(nc.tone || 'positive', colors);
    addCard(slide, { x: rx, y: lowY, w: rw, h: lowH, fill: colors.surface, borderColor: pal.border }, tokens);
    if (nc.badge) {
      addPill(slide, nc.badge, { x: rx + 0.2, y: lowY + 0.16, w: 2.05, h: 0.28, tone: nc.tone || 'positive' }, tokens);
    }
    slide.addText(nc.title || '', {
      x: rx + 0.2,
      y: lowY + (nc.badge ? 0.52 : 0.2),
      w: rw - 0.4,
      h: 0.34,
      fontFace: typography.fontFamily,
      fontSize: 13,
      bold: true,
      color: colors.textPrimary,
      margin: 0,
    });
    const items = nc.items || [];
    items.forEach((it, idx) => {
      const iy = lowY + 0.96 + idx * 0.62;
      slide.addText(it.label || '', {
        x: rx + 0.2,
        y: iy,
        w: rw - 0.4,
        h: 0.22,
        fontFace: typography.fontFamily,
        fontSize: 9.5,
        color: colors.textMuted,
        margin: 0,
      });
      slide.addText(it.value || '', {
        x: rx + 0.2,
        y: iy + 0.21,
        w: rw - 0.4,
        h: 0.32,
        fontFace: typography.fontFamily,
        fontSize: 15,
        bold: true,
        color: idx === items.length - 1 ? pal.fg : colors.textPrimary,
        margin: 0,
      });
    });
  }
}
