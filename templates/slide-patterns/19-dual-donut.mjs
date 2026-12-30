import { addChrome, addCard, addPill, addImageFit, resolveTone } from './_shared.mjs';

/**
 * Pattern 19: Dual-Donut Comparative Split (v5.0)
 * Apple Keynote visual alternative to consecutive vertical bar charts (e.g., Summer 70 % vs Winter 96 %,
 * Baseline vs Optimized). Each side renders either:
 *   - A pre-rendered 300-DPI Matplotlib Donut PNG (`panel.visualPath` via scripts/generate-donut.py), OR
 *   - A native editable PowerPoint Doughnut chart (`panel.slices[]`) with centered KPI callout
 * paired with crisp single-line color-coded side legends and an optional bottom takeaway strip.
 */
export function render(slide, data, ctx) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  addChrome(slide, data, ctx);

  const panels = Array.isArray(p.panels) && p.panels.length > 0
    ? p.panels.slice(0, 2)
    : [p.left, p.right].filter(Boolean);

  // Graceful empty fallback (e.g., schema smoke tests passing props: {})
  const effectivePanels = panels.length > 0
    ? panels
    : [
        {
          title: 'Régime A',
          badge: 'Référence',
          tone: 'primary',
          centerValue: '70 %',
          centerLabel: 'Poste dominant',
          slices: [
            { label: 'Poste principal', value: 70, color: colors.accentPrimary, detail: '70 %' },
            { label: 'Postes annexes', value: 30, color: colors.accentTeal, detail: '30 %' },
          ],
        },
        {
          title: 'Régime B',
          badge: 'Comparaison',
          tone: 'teal',
          centerValue: '96 %',
          centerLabel: 'Poste dominant',
          slices: [
            { label: 'Poste principal', value: 96, color: colors.accentPrimary, detail: '96 %' },
            { label: 'Postes annexes', value: 4, color: colors.accentTeal, detail: '4 %' },
          ],
        },
      ];

  const hasTakeaway = Boolean(p.takeaway || p.bottomBanner);
  const topY = grid.bodyZone.y + 0.08;
  const cardH = hasTakeaway ? 4.26 : 5.05;
  const gap = 0.34;
  const count = effectivePanels.length;
  const cardW = (grid.contentWidth - gap * (count - 1)) / count;

  effectivePanels.forEach((panel, idx) => {
    const cx = grid.marginX + idx * (cardW + gap);
    const pal = resolveTone(panel.tone || (idx === 0 ? 'primary' : 'teal'), colors);

    addCard(slide, { x: cx, y: topY, w: cardW, h: cardH, fill: colors.surface, borderColor: colors.border }, tokens);

    // Header inside card: title on left, subtle badge on right
    const badgeW = panel.badge ? Math.min(1.95, cardW * 0.34) : 0;
    slide.addText(panel.title || '', {
      x: cx + 0.24,
      y: topY + 0.18,
      w: cardW - 0.48 - (badgeW ? badgeW + 0.12 : 0),
      h: 0.4,
      fontFace: typography.fontFamily,
      fontSize: 15,
      bold: true,
      color: colors.textPrimary,
      valign: 'middle',
      margin: 0,
    });
    if (panel.badge) {
      addPill(
        slide,
        panel.badge,
        { x: cx + cardW - badgeW - 0.22, y: topY + 0.22, w: badgeW, h: 0.32, tone: panel.tone || 'primary' },
        tokens
      );
    }

    // Crisp hairline divider under card header
    slide.addShape('line', {
      x: cx + 0.24,
      y: topY + 0.68,
      w: cardW - 0.48,
      h: 0,
      line: { color: colors.borderSubtle, pt: 0.6 },
    });

    const innerTop = topY + 0.84;
    const innerH = cardH - 1.02;
    const donutSize = Math.min(2.75, innerH - 0.1, cardW * 0.46);
    const donutX = cx + 0.24;
    const donutY = innerTop + (innerH - donutSize) / 2;

    if (panel.visualPath) {
      addImageFit(
        slide,
        panel.visualPath,
        { x: donutX, y: donutY, w: donutSize, h: donutSize },
        baseDir
      );
    } else if (Array.isArray(panel.slices) && panel.slices.length > 0) {
      const labels = panel.slices.map((s) => s.label || '');
      const values = panel.slices.map((s) => Number(s.value || 0));
      const sliceColors = panel.slices.map((s, si) =>
        String(s.color || (si === 0 ? pal.fg : colors.accentTeal)).replace(/^#/, '')
      );
      slide.addChart(
        'doughnut',
        [{ name: panel.title || 'Part', labels, values }],
        {
          x: donutX,
          y: donutY,
          w: donutSize,
          h: donutSize,
          holeSize: panel.holeSize ?? 66,
          chartColors: sliceColors,
          showTitle: false,
          showLegend: false,
          showValue: false,
          showPercent: false,
          showLegendKey: false,
          dataBorder: { pt: 2, color: colors.surface },
          plotArea: { border: { pt: 0, color: colors.surface } },
        }
      );

      // Centered KPI value & sublabel cleanly inside the ring hole
      if (panel.centerValue) {
        const cColor = String(panel.centerColor || pal.fg).replace(/^#/, '');
        const hasSub = Boolean(panel.centerLabel);
        slide.addText(panel.centerValue, {
          x: donutX + donutSize * 0.18,
          y: donutY + donutSize * (hasSub ? 0.30 : 0.36),
          w: donutSize * 0.64,
          h: donutSize * 0.28,
          fontFace: typography.fontFamily,
          fontSize: panel.centerFontSize || 24,
          bold: true,
          color: cColor,
          align: 'center',
          valign: 'middle',
          margin: 0,
        });
        if (hasSub) {
          slide.addText(panel.centerLabel, {
            x: donutX + donutSize * 0.16,
            y: donutY + donutSize * 0.56,
            w: donutSize * 0.68,
            h: donutSize * 0.18,
            fontFace: typography.fontFamily,
            fontSize: 10,
            bold: true,
            color: colors.textSecondary,
            align: 'center',
            valign: 'top',
            margin: 0,
          });
        }
      }
    }

    // Crisp side legend (generous width to prevent awkward orphan word wraps)
    const legendItems = Array.isArray(panel.legendItems) && panel.legendItems.length > 0
      ? panel.legendItems
      : (panel.slices || []).map((s) => ({
          color: s.color || pal.fg,
          label: s.label || '',
          value: s.detail || (s.value != null ? String(s.value) : ''),
        }));

    if (legendItems.length > 0) {
      const legX = donutX + donutSize + 0.26;
      const legW = cx + cardW - legX - 0.22;
      const rowH = Math.min(0.68, innerH / Math.max(1, legendItems.length));
      const totalLegH = rowH * legendItems.length;
      const startLegY = innerTop + (innerH - totalLegH) / 2;

      legendItems.forEach((item, li) => {
        const ly = startLegY + li * rowH;
        const dotColor = String(item.color || pal.fg).replace(/^#/, '');

        slide.addShape('ellipse', {
          x: legX,
          y: ly + 0.1,
          w: 0.14,
          h: 0.14,
          fill: { color: dotColor },
          line: { color: dotColor, pt: 0 },
        });

        slide.addText(item.label || '', {
          x: legX + 0.22,
          y: ly + 0.02,
          w: legW - 0.22,
          h: 0.28,
          fontFace: typography.fontFamily,
          fontSize: 11.5,
          bold: true,
          color: colors.textPrimary,
          valign: 'middle',
          margin: 0,
        });

        if (item.value) {
          slide.addText(item.value, {
            x: legX + 0.22,
            y: ly + 0.3,
            w: legW - 0.22,
            h: 0.26,
            fontFace: typography.fontFamily,
            fontSize: 10,
            color: colors.textSecondary,
            valign: 'top',
            margin: 0,
          });
        }
      });
    }
  });

  // Optional bottom takeaway strip
  if (hasTakeaway) {
    const tk = p.takeaway || p.bottomBanner;
    const tkText = typeof tk === 'string' ? tk : (tk.text || tk.detail || tk.title || '');
    const tkTone = typeof tk === 'object' ? (tk.tone || 'primary') : 'primary';
    const pal = resolveTone(tkTone, colors);
    const by = topY + cardH + 0.22;
    const bh = Math.max(0.56, grid.bodyZone.maxY - by - 0.04);

    addCard(slide, { x: grid.marginX, y: by, w: grid.contentWidth, h: bh, fill: pal.bg, borderColor: pal.border, borderPt: 0.75 }, tokens);
    slide.addText(tkText, {
      x: grid.marginX + 0.26,
      y: by + 0.06,
      w: grid.contentWidth - 0.52,
      h: bh - 0.12,
      fontFace: typography.fontFamily,
      fontSize: 12,
      bold: true,
      color: colors.textPrimary,
      align: 'center',
      valign: 'middle',
      margin: 0,
    });
  }
}
