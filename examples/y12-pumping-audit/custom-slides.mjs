/**
 * Bespoke Custom Slide Renderers for Y-12 Pumping Energy Audit (industrial-contrast theme)
 * Demonstrates true creative freedom using Visual Studio's composable layout-primitives.mjs.
 */

export function industrialCover(slide, data, ctx) {
  const { primitives } = ctx;
  const p = data.props || {};
  primitives.fullBleedHero(slide, data, ctx, {
    bg: 'F8FAFC',
    tone: 'primary',
    eyebrow: p.eyebrow,
    subtitle: data.subtitle,
    titleSize: 38,
    titleY: 1.72,
    imageSlot: p.imageSlot,
    metaItems: p.metaItems,
  });
}

export function baselineFlow(slide, data, ctx) {
  ctx.primitives.horizontalFlow(slide, data, ctx, {
    steps: data.props?.steps || [],
  });
}

export function hqDiagnostic(slide, data, ctx) {
  const p = data.props || {};
  ctx.primitives.asymmetricSplit(slide, data, ctx, {
    ratio: 0.65,
    visualSide: 'left',
    visualPath: p.visualPath,
    leadStat: p.leadStat,
    points: p.points,
  });
}

export function beforeAfterContrast(slide, data, ctx) {
  const p = data.props || {};
  ctx.primitives.contrastBand(slide, data, ctx, {
    leftBg: 'EDF2F7',
    rightBg: 'FFFFFF',
    left: p.left,
    right: p.right,
  });
}

export function savingsClimax(slide, data, ctx) {
  const p = data.props || {};
  ctx.primitives.statementSlide(slide, data, ctx, {
    hideHeader: true,
    tone: 'positive',
    eyebrow: p.eyebrow,
    statement: p.statement,
    fontSize: 96,
    substatement: p.substatement,
    metrics: p.metrics,
  });
}

export function fieldValidation(slide, data, ctx) {
  const p = data.props || {};
  ctx.primitives.compactDataStrip(slide, data, ctx, {
    stripPosition: 'top',
    stats: p.stats,
    visualPath: p.visualPath,
  });
}

export function industrialClosing(slide, data, ctx) {
  ctx.primitives.editorialColumns(slide, data, ctx, {
    columns: data.props?.columns || [],
  });
}
