import { addChrome, addCard, addImageFit, addImageSlot, addPill, resolveTone } from './_shared.mjs';

/**
 * Pattern 10: Results Dashboard with Clean Charts
 * Supports:
 *  - mode 'plots-and-table': Top chart figure + bottom compact quantitative summary table
 *  - mode 'small-multiples': 6-panel (2x3) small-multiples comparison dashboard with delta pills
 */
export function render(slide, data, ctx) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid } = tokens;
  const p = data.props || {};
  const mode = p.mode || 'plots-and-table';
  addChrome(slide, data, ctx);

  const topY = grid.bodyZone.y;
  const bodyH = grid.bodyZone.h;

  if (mode === 'small-multiples') {
    const panels = (p.panels || []).slice(0, 6);
    const cols = 3;
    const rows = 2;
    const gapX = 0.2;
    const gapY = 0.2;
    const pw = (grid.contentWidth - gapX * (cols - 1)) / cols;
    const ph = (bodyH - gapY * (rows - 1)) / rows;

    panels.forEach((panel, idx) => {
      const r = Math.floor(idx / cols);
      const c = idx % cols;
      const px = grid.marginX + c * (pw + gapX);
      const py = topY + r * (ph + gapY);
      const pal = resolveTone(panel.tone || 'primary', colors);

      addCard(slide, { x: px, y: py, w: pw, h: ph, fill: colors.surface, borderColor: colors.border }, tokens);
      slide.addText(panel.title || '', {
        x: px + 0.16,
        y: py + 0.14,
        w: pw - 1.35,
        h: 0.3,
        fontFace: typography.fontFamily,
        fontSize: 11.5,
        bold: true,
        color: colors.textPrimary,
        margin: 0,
      });
      if (panel.delta) {
        addPill(slide, panel.delta, { x: px + pw - 1.15, y: py + 0.14, w: 1.0, h: 0.26, tone: panel.tone || 'positive' }, tokens);
      }
      slide.addText(panel.value || '', {
        x: px + 0.16,
        y: py + 0.62,
        w: pw - 0.32,
        h: 0.68,
        fontFace: typography.fontFamily,
        fontSize: 28,
        bold: true,
        color: pal.fg,
        margin: 0,
      });
      slide.addText(panel.baseline || '', {
        x: px + 0.16,
        y: py + 1.38,
        w: pw - 0.32,
        h: 0.3,
        fontFace: typography.fontFamily,
        fontSize: 10,
        color: colors.textMuted,
        margin: 0,
      });
      if (panel.note) {
        slide.addText(panel.note, {
          x: px + 0.16,
          y: py + 1.72,
          w: pw - 0.32,
          h: ph - 1.84,
          fontFace: typography.fontFamily,
          fontSize: 9.5,
          color: colors.textSecondary,
          margin: 0,
        });
      }
    });
    return;
  }

  // Default: 'plots-and-table' (supports native editable PowerPoint charts OR Matplotlib visualPath)
  const chartH = p.summaryRows ? 3.52 : bodyH;
  addCard(slide, { x: grid.marginX, y: topY, w: grid.contentWidth, h: chartH, fill: colors.surface, borderColor: colors.border }, tokens);

  if (Array.isArray(p.nativeCharts) && p.nativeCharts.length > 0) {
    const charts = p.nativeCharts.slice(0, 2);
    const gap = 0.28;
    const innerX = grid.marginX + 0.18;
    const innerW = grid.contentWidth - 0.36;
    const cw = (innerW - gap * (charts.length - 1)) / charts.length;
    const ch = chartH - 0.24;

    charts.forEach((cfg, idx) => {
      const cx = innerX + idx * (cw + gap);
      const chartData = [
        {
          name: cfg.seriesName || cfg.title || 'Valeur',
          labels: cfg.labels || [],
          values: cfg.values || [],
        },
      ];
      slide.addChart(cfg.type || 'bar', chartData, {
        x: cx,
        y: topY + 0.12,
        w: cw,
        h: ch,
        barDir: cfg.barDir || 'col',
        barGrouping: 'clustered',
        barGapWidthPct: 65,
        chartColors: (cfg.colors || [colors.accentPrimary]).map((c) => c.replace(/^#/, '')),
        showTitle: Boolean(cfg.title),
        title: cfg.title || '',
        titleFontFace: typography.fontFamily,
        titleFontSize: 11,
        titleColor: colors.textPrimary,
        showLegend: false,
        showValue: true,
        dataLabelPosition: 'outEnd',
        dataLabelFontFace: typography.fontFamily,
        dataLabelFontSize: 9.5,
        dataLabelColor: colors.textPrimary,
        dataLabelFormatCode: cfg.valueFormat || '0.00',
        catAxisLabelFontFace: typography.fontFamily,
        catAxisLabelFontSize: 9,
        catAxisLabelColor: colors.textSecondary,
        catAxisLineShow: true,
        catAxisLineColor: colors.border,
        valAxisLabelFontFace: typography.fontFamily,
        valAxisLabelFontSize: 9,
        valAxisLabelColor: colors.textMuted,
        valAxisMinVal: cfg.minVal ?? 0,
        valAxisMaxVal: cfg.maxVal,
        valAxisTitle: cfg.yAxisTitle || '',
        showValAxisTitle: Boolean(cfg.yAxisTitle),
        valAxisTitleFontFace: typography.fontFamily,
        valAxisTitleFontSize: 9,
        valAxisTitleColor: colors.textSecondary,
        valGridLine: { color: colors.chartGrid, size: 0.5 },
        catGridLine: { style: 'none' },
        plotArea: { border: { pt: 0, color: colors.surface } },
      });
    });
  } else if (p.visualPath) {
    addImageFit(slide, p.visualPath, { x: grid.marginX + 0.16, y: topY + 0.12, w: grid.contentWidth - 0.32, h: chartH - 0.24 }, baseDir);
  } else if (p.imageSlot) {
    addImageSlot(slide, p.imageSlot, { x: grid.marginX + 0.16, y: topY + 0.12, w: grid.contentWidth - 0.32, h: chartH - 0.24 }, tokens);
  }

  if (Array.isArray(p.summaryRows) && p.summaryRows.length > 0) {
    const ty = topY + chartH + 0.18;
    const th = grid.bodyZone.maxY - ty;
    const headers = (p.summaryHeaders || []).map((h) => ({
      text: h,
      options: { bold: true, color: colors.textPrimary, fill: { color: colors.canvas }, align: 'center', valign: 'middle' },
    }));
    const rows = [
      headers,
      ...p.summaryRows.map((r) =>
        r.cells.map((cell, ci) => {
          const isAlert = r.tone === 'negative';
          const isOk = r.tone === 'positive';
          const isImportantCol = ci === 0 || ci === 2 || ci === 3;
          const cellFill = isAlert
            ? colors.semanticNegativeLight
            : isOk && isImportantCol
              ? colors.semanticPositiveLight
              : colors.surface;
          return {
            text: cell,
            options: {
              bold: ci === 0 || isAlert || (isOk && ci === 2),
              color: isAlert ? colors.semanticNegative : isOk && ci >= 2 ? colors.semanticPositive : colors.textPrimary,
              fill: { color: cellFill },
              align: 'center',
              valign: 'middle',
            },
          };
        })
      ),
    ];

    slide.addTable(rows, {
      x: grid.marginX,
      y: ty,
      w: grid.contentWidth,
      h: th,
      colW: p.colW || undefined,
      fontFace: typography.fontFamily,
      fontSize: 10,
      border: { type: 'solid', color: colors.borderSubtle, pt: 0.5 },
      align: 'center',
      valign: 'middle',
      margin: [0.03, 0.08, 0.03, 0.08],
    });
  }
}
