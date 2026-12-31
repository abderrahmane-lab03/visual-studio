import { addChrome, addCard, addPill, resolveTone } from './_shared.mjs';

/**
 * Pattern 15: Technical Conclusion & Prioritized Next Steps (v5.0)
 * Supports two clean modes:
 *   1. Airy Keynote Mode (v5.0, when props.kpiStrip or props.pillars is supplied):
 *      - Sleek top KPI / equipment selection bar with transparent raw source provenance sublabel
 *        (e.g., "~7 kW" headline + "Calcul HAP : 6,2 kW (+10-15 % marge)" underneath)
 *      - 3 airy single-sentence closing pillars (zero dense bullet walls)
 *      - Optional subtle closing takeaway banner
 *   2. Classic Two-Column Mode (backward compatible when props.achievements / props.roadmap are used)
 */
export function render(slide, data, ctx) {
  const { tokens } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const hasClosing = Boolean(p.closingTakeaway);

  // Mode 1: Airy Keynote Closing (kpiStrip + 3 single-sentence pillars)
  if ((Array.isArray(p.kpiStrip) && p.kpiStrip.length > 0) || (Array.isArray(p.pillars) && p.pillars.length > 0)) {
    const kpis = (p.kpiStrip || []).slice(0, 4);
    const pillars = (p.pillars || []).slice(0, 3);
    let curY = topY + 0.06;

    if (kpis.length > 0) {
      const gap = 0.22;
      const kw = (grid.contentWidth - gap * (kpis.length - 1)) / kpis.length;
      const kh = 1.56;

      kpis.forEach((k, idx) => {
        const kx = grid.marginX + idx * (kw + gap);
        const pal = resolveTone(k.tone || 'primary', colors);
        addCard(slide, { x: kx, y: curY, w: kw, h: kh, fill: colors.surface, borderColor: pal.border, borderPt: 1.0 }, tokens);

        slide.addText(k.value || '', {
          x: kx + 0.14,
          y: curY + 0.18,
          w: kw - 0.28,
          h: 0.54,
          fontFace: typography.fontFamily,
          fontSize: k.fontSize || 27,
          bold: true,
          color: pal.fg,
          align: 'center',
          valign: 'middle',
          margin: 0,
        });
        slide.addText(k.label || '', {
          x: kx + 0.14,
          y: curY + 0.76,
          w: kw - 0.28,
          h: 0.3,
          fontFace: typography.fontFamily,
          fontSize: 11.5,
          bold: true,
          color: colors.textPrimary,
          align: 'center',
          valign: 'middle',
          margin: 0,
        });
        if (k.sourceNote || k.sublabel) {
          slide.addText(k.sourceNote || k.sublabel, {
            x: kx + 0.12,
            y: curY + 1.08,
            w: kw - 0.24,
            h: 0.34,
            fontFace: typography.fontFamily,
            fontSize: 9.5,
            color: colors.textMuted,
            align: 'center',
            valign: 'top',
            margin: 0,
          });
        }
      });
      curY += kh + 0.34;
    }

    if (pillars.length > 0) {
      const gap = 0.28;
      const pw = (grid.contentWidth - gap * (pillars.length - 1)) / pillars.length;
      const bottomLimit = hasClosing ? grid.bodyZone.maxY - 0.88 : grid.bodyZone.maxY - 0.1;
      const ph = Math.max(1.9, bottomLimit - curY);

      pillars.forEach((pl, idx) => {
        const px = grid.marginX + idx * (pw + gap);
        const pal = resolveTone(pl.tone || 'primary', colors);
        addCard(slide, { x: px, y: curY, w: pw, h: ph, fill: colors.surface, borderColor: colors.border }, tokens);

        if (pl.kicker) {
          slide.addText(pl.kicker, {
            x: px + 0.24,
            y: curY + 0.2,
            w: pw - 0.48,
            h: 0.24,
            fontFace: typography.fontFamily,
            fontSize: 10,
            bold: true,
            color: pal.fg,
            valign: 'middle',
            margin: 0,
          });
        }

        slide.addText(pl.title || '', {
          x: px + 0.24,
          y: curY + (pl.kicker ? 0.46 : 0.24),
          w: pw - 0.48,
          h: 0.44,
          fontFace: typography.fontFamily,
          fontSize: 14,
          bold: true,
          color: pl.kicker ? colors.textPrimary : pal.fg,
          valign: 'middle',
          margin: 0,
        });

        slide.addText(pl.sentence || pl.detail || '', {
          x: px + 0.24,
          y: curY + (pl.kicker ? 0.94 : 0.74),
          w: pw - 0.48,
          h: Math.max(0.7, ph - 1.12),
          fontFace: typography.fontFamily,
          fontSize: 11.5,
          color: colors.textSecondary,
          valign: 'top',
          margin: 0,
        });
      });
    }

    if (hasClosing) {
      const cy = grid.bodyZone.maxY - 0.72;
      const ch = 0.68;
      addCard(slide, { x: grid.marginX, y: cy, w: grid.contentWidth, h: ch, fill: colors.accentPrimaryLight, borderColor: colors.accentPrimary }, tokens);
      slide.addText(p.closingTakeaway, {
        x: grid.marginX + 0.26,
        y: cy + 0.08,
        w: grid.contentWidth - 0.52,
        h: ch - 0.16,
        fontFace: typography.fontFamily,
        fontSize: 12,
        bold: true,
        color: colors.textPrimary,
        align: 'center',
        valign: 'middle',
        margin: 0,
      });
    }
    return;
  }

  // Mode 2: Classic Two-Column Conclusion (100% backward compatible)
  const colH = hasClosing ? 4.22 : grid.bodyZone.h;
  const colW = (grid.contentWidth - 0.28) / 2;

  addCard(slide, { x: grid.marginX, y: topY, w: colW, h: colH, fill: colors.surface, borderColor: colors.border }, tokens);
  addPill(slide, p.achievementsBadge || 'Acquis du modèle', { x: grid.marginX + 0.22, y: topY + 0.2, w: 2.15, h: 0.3, tone: 'positive' }, tokens);

  const ach = (p.achievements || []).slice(0, 3);
  ach.forEach((item, idx) => {
    const iy = topY + 0.7 + idx * 1.12;
    if (idx > 0) {
      slide.addShape('line', {
        x: grid.marginX + 0.22,
        y: iy - 0.1,
        w: colW - 0.44,
        h: 0,
        line: { color: colors.borderSubtle, pt: 0.5 },
      });
    }
    slide.addText(item.title || '', {
      x: grid.marginX + 0.22,
      y: iy,
      w: colW - 0.44,
      h: 0.32,
      fontFace: typography.fontFamily,
      fontSize: 13,
      bold: true,
      color: colors.textPrimary,
      margin: 0,
    });
    slide.addText(item.detail || '', {
      x: grid.marginX + 0.22,
      y: iy + 0.36,
      w: colW - 0.44,
      h: 0.6,
      fontFace: typography.fontFamily,
      fontSize: 10.5,
      color: colors.textSecondary,
      margin: 0,
    });
  });

  const rx = grid.marginX + colW + 0.28;
  addCard(slide, { x: rx, y: topY, w: colW, h: colH, fill: colors.surface, borderColor: colors.accentPrimary }, tokens);
  addPill(slide, p.roadmapBadge || 'Feuille de route', { x: rx + 0.22, y: topY + 0.2, w: 2.15, h: 0.3, tone: 'primary' }, tokens);

  const steps = (p.roadmap || []).slice(0, 3);
  steps.forEach((st, idx) => {
    const sy = topY + 0.7 + idx * 1.12;
    const pal = resolveTone(st.tone || 'primary', colors);
    if (idx > 0) {
      slide.addShape('line', {
        x: rx + 0.22,
        y: sy - 0.1,
        w: colW - 0.44,
        h: 0,
        line: { color: colors.borderSubtle, pt: 0.5 },
      });
    }
    addPill(slide, st.step || `0${idx + 1}`, { x: rx + 0.22, y: sy + 0.04, w: 0.56, h: 0.3, tone: st.tone || 'primary' }, tokens);
    slide.addText(st.title || '', {
      x: rx + 0.9,
      y: sy,
      w: colW - 1.12,
      h: 0.34,
      fontFace: typography.fontFamily,
      fontSize: 13,
      bold: true,
      color: pal.fg,
      margin: 0,
    });
    slide.addText(st.target || '', {
      x: rx + 0.9,
      y: sy + 0.38,
      w: colW - 1.12,
      h: 0.58,
      fontFace: typography.fontFamily,
      fontSize: 10.5,
      color: colors.textSecondary,
      margin: 0,
    });
  });

  if (hasClosing) {
    const cy = topY + colH + 0.2;
    const ch = grid.bodyZone.maxY - cy;
    addCard(slide, { x: grid.marginX, y: cy, w: grid.contentWidth, h: ch, fill: colors.accentPrimaryLight, borderColor: colors.accentPrimary }, tokens);
    slide.addText(p.closingTakeaway, {
      x: grid.marginX + 0.26,
      y: cy + 0.1,
      w: grid.contentWidth - 0.52,
      h: ch - 0.2,
      fontFace: typography.fontFamily,
      fontSize: 12.5,
      bold: true,
      color: colors.textPrimary,
      align: 'center',
      valign: 'middle',
      margin: 0,
    });
  }
}
