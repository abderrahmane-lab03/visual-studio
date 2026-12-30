#!/usr/bin/env node
/**
 * Visual Studio (v5.0) — Theme-Driven & Custom-Slide Editable PowerPoint Builder
 * Loads base design tokens + project-design-brief.json + selected theme archetype,
 * enforces v4.3 native chart & Morph progress bar defaults, and dynamically executes
 * per-project bespoke slide renderers (<project-dir>/custom-slides.mjs) or reusable patterns.
 *
 * Usage: node scripts/build-deck.mjs <path/to/deck.json> <path/to/output.pptx>
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import PptxGenJS from 'pptxgenjs';
import { PATTERNS } from '../templates/slide-patterns/index.mjs';
import { PRIMITIVES, prepareNativeChart, addNativeChart, formatChartNumberCode } from '../templates/layout-primitives.mjs';

export { prepareNativeChart, addNativeChart, formatChartNumberCode };

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const SKILL_ROOT = path.resolve(__dirname, '..');
const TOKENS_PATH = path.join(SKILL_ROOT, 'templates', 'design-tokens.json');
const THEMES_DIR = path.join(SKILL_ROOT, 'templates', 'themes');

export function loadTokens() {
  return JSON.parse(fs.readFileSync(TOKENS_PATH, 'utf8'));
}

export function loadTheme(themeId) {
  const rawId = themeId || 'keynote-light';
  const id = rawId === 'studio-dark' ? 'studio-light' : rawId;
  const p = path.join(THEMES_DIR, `${id}.json`);
  if (!fs.existsSync(p)) {
    throw new Error(`Unknown theme archetype "${id}" (expected ${p})`);
  }
  return JSON.parse(fs.readFileSync(p, 'utf8'));
}

function stripHash(hex) {
  return typeof hex === 'string' ? hex.replace(/^#/, '') : hex;
}

export function resolveSlideTokens(baseTokens, theme, brief, slideData) {
  const colors = { ...baseTokens.colors, ...(theme.colors || {}) };

  // Apply custom palette overrides from project-design-brief.json if provided
  if (brief?.color_palette) {
    const bp = brief.color_palette;
    if (bp.primary) colors.accentPrimary = stripHash(bp.primary);
    if (bp.secondary) colors.accentTeal = stripHash(bp.secondary);
    if (bp.positive) colors.semanticPositive = stripHash(bp.positive);
    if (bp.alert) colors.semanticNegative = stripHash(bp.alert);
    if (bp.caution) colors.semanticCaution = stripHash(bp.caution);
  }

  // Per-slide surface override ("dark" | "light")
  const surfaceMode = slideData.surface || theme.defaultSurface || 'light';
  if (surfaceMode === 'dark' && theme.darkSurface) {
    Object.assign(colors, theme.darkSurface);
    colors.canvasWhite = colors.canvas;
  } else if (surfaceMode === 'light' && theme.lightSurface) {
    Object.assign(colors, theme.lightSurface);
    colors.canvasWhite = colors.canvas;
  }

  return {
    ...baseTokens,
    colors,
    surfaces: { ...baseTokens.surfaces, ...(theme.surfaces || {}) },
    activeTheme: theme.id,
    activeSurface: surfaceMode,
  };
}

export async function buildDeck(specPath, outputPath, explicitBriefPath = null) {
  const absSpec = path.resolve(specPath);
  const absOut = path.resolve(outputPath);
  const baseDir = path.dirname(absSpec);
  const spec = JSON.parse(fs.readFileSync(absSpec, 'utf8'));
  const baseTokens = loadTokens();

  if (!spec.meta || !Array.isArray(spec.slides) || spec.slides.length === 0) {
    throw new Error('Invalid deck.json: missing meta or non-empty slides array.');
  }

  // Load project-design-brief.json (explicit --brief flag or auto-detected next to deck.json)
  const briefPath = explicitBriefPath
    ? path.resolve(explicitBriefPath)
    : path.join(baseDir, spec.meta.designBrief || 'project-design-brief.json');
  const brief = fs.existsSync(briefPath) ? JSON.parse(fs.readFileSync(briefPath, 'utf8')) : null;

  const themeId = spec.meta.theme || brief?.theme_archetype || 'keynote-light';
  const theme = loadTheme(themeId);

  // Dynamically load per-project custom-slides.mjs if present
  const customSlidesPath = path.join(baseDir, 'custom-slides.mjs');
  let customRenderers = {};
  if (fs.existsSync(customSlidesPath)) {
    customRenderers = await import(pathToFileURL(customSlidesPath).href);
  }

  const pptx = new PptxGenJS();
  pptx.defineLayout({
    name: 'VS_WIDESCREEN_16_9',
    width: baseTokens.meta.slideWidthIn,
    height: baseTokens.meta.slideHeightIn,
  });
  pptx.layout = 'VS_WIDESCREEN_16_9';
  pptx.title = spec.meta.title || 'Visual Studio Deck';
  pptx.subject = spec.meta.subtitle || '';
  pptx.author = spec.meta.author || 'Visual Studio';
  pptx.company = spec.meta.institution || '';

  const totalSlides = spec.slides.length;
  const isUnnumberedSlide = (s) => Boolean(s.hidden || s.unnumbered || s.pattern === '18-thank-you');
  const visibleTotalSlides = spec.slides.filter((s) => !isUnnumberedSlide(s)).length;
  const slideIdMap = {};
  spec.slides.forEach((s, i) => {
    if (s.id) slideIdMap[s.id] = i + 1;
    if (s.annexId) slideIdMap[s.annexId] = i + 1;
  });

  let visibleIdx = 0;
  for (let idx = 0; idx < totalSlides; idx++) {
    const slideData = spec.slides[idx];
    const unnumbered = isUnnumberedSlide(slideData);
    if (!unnumbered) visibleIdx += 1;
    const slideTokens = resolveSlideTokens(baseTokens, theme, brief, slideData);
    const slide = pptx.addSlide();
    const ctx = {
      tokens: slideTokens,
      theme,
      brief,
      primitives: PRIMITIVES,
      baseDir,
      slideIndex: idx + 1,
      totalSlides,
      visibleSlideIndex: unnumbered ? null : visibleIdx,
      visibleTotalSlides,
      slideIdMap,
      meta: spec.meta,
    };

    if (slideData.pattern === 'custom') {
      const fnName = slideData.renderer;
      const customFn = customRenderers[fnName] || customRenderers.default?.[fnName];
      if (typeof customFn !== 'function') {
        throw new Error(
          `Slide ${idx + 1} (${slideData.id}): custom renderer "${fnName}" not found in ${customSlidesPath}`
        );
      }
      customFn(slide, slideData, ctx);
    } else {
      const renderer = PATTERNS[slideData.pattern];
      if (!renderer) {
        throw new Error(`Slide ${idx + 1} (${slideData.id}): unknown pattern "${slideData.pattern}"`);
      }
      renderer(slide, slideData, ctx);
    }

    // Optional persistent !! Morph anchor(s) & creative Morph elements (traveling focus contours, zoom frames, etc.)
    const morphList = [];
    if (slideData.morphAnchor) morphList.push(slideData.morphAnchor);
    if (Array.isArray(slideData.morphElements)) morphList.push(...slideData.morphElements);
    for (const ma of morphList) {
      const hasFill = ma.fill && ma.fill !== 'none' && ma.fill !== 'transparent';
      const borderHex = stripHash(ma.borderColor || (hasFill ? ma.fill : slideTokens.colors.accentPrimary));
      const borderPt = ma.borderPt ?? (hasFill ? 0 : 2.0);
      const shapeOpts = {
        x: ma.x,
        y: ma.y,
        w: ma.w,
        h: ma.h,
        rectRadius: ma.rectRadius ?? 0.12,
        ...(hasFill
          ? { fill: { color: stripHash(ma.fill), ...(ma.transparency != null ? { transparency: ma.transparency } : {}) } }
          : { fill: { type: 'none' } }),
        line: { color: borderHex, pt: borderPt, ...(ma.dashType ? { dashType: ma.dashType } : {}) },
        objectName: ma.morphId,
      };
      if (ma.text) {
        slide.addText(ma.text, {
          shape: ma.shape || 'roundRect',
          ...shapeOpts,
          fontFace: slideTokens.typography.fontFamily,
          fontSize: ma.fontSize ?? 11,
          bold: ma.bold ?? true,
          color: stripHash(ma.textColor || borderHex),
          align: ma.align || 'center',
          valign: 'middle',
          margin: 0,
        });
      } else {
        slide.addShape(ma.shape || 'roundRect', shapeOpts);
      }
    }

    // Optional continuous Morph progress bar (!!nav_cursor) on content slides
    if (slideData.morphProgress) {
      PRIMITIVES.addMorphProgressBar(slide, slideData.morphProgress, slideTokens);
    }

    // Optional bidirectional solid-fill jump buttons (e.g. Conclusion <-> Hidden Q&A Annex)
    if (Array.isArray(slideData.jumpButtons)) {
      for (const btn of slideData.jumpButtons) {
        PRIMITIVES.addJumpButton(slide, btn, slideTokens, ctx);
      }
    }

    // v5.0: Structured clickScript (+ optional 🧠 IDÉE CLÉ) -> [À L'ÉCRAN] + 👉 [CLIC N → Affiche : ...] in Speaker Notes
    if (slideData.clickScript && typeof slideData.clickScript === 'object') {
      const cs = slideData.clickScript;
      const parts = [];
      const keyIdea = cs.keyIdea || slideData.keyIdea;
      if (keyIdea) {
        parts.push(`🧠 IDÉE CLÉ : ${keyIdea}`);
      }
      if (cs.onScreen || cs.intro) {
        parts.push(`[À L'ÉCRAN : ${cs.onScreen || 'Cadrage initial'}]\n${cs.intro || ''}`.trim());
      }
      if (Array.isArray(cs.clicks)) {
        cs.clicks.forEach((c, cIdx) => {
          const n = c.num ?? cIdx + 1;
          parts.push(`👉 [CLIC ${n} → Affiche : ${c.label || `Bloc ${n}`}]\n${c.text || ''}`.trim());
        });
      }
      if (cs.transition) {
        parts.push(`→ Transition : ${cs.transition}`);
      }
      if (parts.length > 0) {
        slide.addNotes(parts.join('\n\n'));
      }
    } else if (slideData.notes) {
      const noteText = slideData.keyIdea && !slideData.notes.includes('IDÉE CLÉ')
        ? `🧠 IDÉE CLÉ : ${slideData.keyIdea}\n\n${slideData.notes}`
        : slideData.notes;
      slide.addNotes(noteText);
    }
  }

  fs.mkdirSync(path.dirname(absOut), { recursive: true });
  await pptx.writeFile({ fileName: absOut });
  return { outputPath: absOut, slideCount: totalSlides, theme: theme.id };
}

// CLI execution (supports both positional <deck> <out> and --deck <deck> --out <out> [--brief <brief>])
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  if (args.includes('--help') || args.includes('-h')) {
    console.log('Visual Studio v5.0 — build-deck.mjs');
    console.log('Usage: node scripts/build-deck.mjs <deck.json> <output.pptx> [--brief <project-design-brief.json>]');
    process.exit(0);
  }
  const getFlag = (f) => {
    const i = args.indexOf(f);
    return i >= 0 ? args[i + 1] : null;
  };
  const specArg = getFlag('--deck') || (!args[0]?.startsWith('--') ? args[0] : null);
  const outArg = getFlag('--out') || (!args[1]?.startsWith('--') ? args[1] : null);
  const briefArg = getFlag('--brief');
  if (!specArg || !outArg) {
    console.error('Usage: node scripts/build-deck.mjs <deck.json> <output.pptx> [--brief <project-design-brief.json>]');
    process.exit(1);
  }
  buildDeck(specArg, outArg, briefArg)
    .then((res) => {
      console.log(`Built ${res.slideCount} slides (theme=${res.theme}) -> ${res.outputPath}`);
    })
    .catch((err) => {
      console.error('Build failed:', err.message);
      process.exit(1);
    });
}
