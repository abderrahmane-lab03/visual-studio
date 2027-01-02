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
import JSZip from 'jszip';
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

function escapeXml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function formatFrenchChartValue(val, valueFormat = '') {
  const num = Number(val);
  if (!Number.isFinite(num)) return String(val ?? '');
  const fmt = String(valueFormat || '');
  // Extract optional quoted suffix e.g. '0.0" %"' -> ' %' or '0.0" kW"' -> ' kW'
  const sufMatch = fmt.match(/"([^"]*)"\s*$/);
  const suffix = sufMatch ? sufMatch[1] : (fmt.includes('%') && !fmt.includes('"') ? ' %' : '');
  const core = fmt.replace(/"[^"]*"/g, '');
  const decMatch = core.match(/[.,](0+)/);
  const decimals = decMatch ? decMatch[1].length : (Number.isInteger(num) ? 0 : 1);
  const fixed = num.toFixed(decimals);
  const [intPart, decPart] = fixed.split('.');
  const groupedInt = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  const frNum = decPart !== undefined ? `${groupedInt},${decPart}` : groupedInt;
  return `${frNum}${suffix}`;
}

/**
 * v5.1: Locale-proof French decimal comma + semantic barColors[] OOXML chart patcher.
 * Guarantees '88,3 %' renders with a French comma on English Windows PowerPoint without losing
 * numeric series data, ByCategory click animation, or showLegendKey="0".
 */
async function polishFrenchChartsInPptx(pptxPath, chartRegistry) {
  const eligible = chartRegistry.filter(
    (entry) => entry.singleSeries && !entry.isStacked && entry.showValue && (entry.frenchLabels || entry.labelColors)
  );
  if (eligible.length === 0) return 0;

  const rawBuf = fs.readFileSync(pptxPath);
  const zip = await JSZip.loadAsync(rawBuf);
  const chartFiles = Object.keys(zip.files)
    .filter((k) => /^ppt\/charts\/chart\d+\.xml$/.test(k))
    .sort((a, b) => Number(a.match(/\d+/)[0]) - Number(b.match(/\d+/)[0]));

  const usedFiles = new Set();
  let patchedCount = 0;

  for (const entry of eligible) {
    // Match exact barChart XML file by numeric series signature (safe even if doughnut/line charts precede it)
    let matchedKey = null;
    const expectedVals = (entry.values || []).map((v) => Number(v));
    for (const cf of chartFiles) {
      if (usedFiles.has(cf)) continue;
      const candidateXml = await zip.file(cf).async('string');
      if (!candidateXml.includes('<c:barChart>')) continue;
      const valBlock = candidateXml.match(/<c:val>[\s\S]*?<\/c:val>/);
      if (!valBlock) continue;
      const foundVals = [...valBlock[0].matchAll(/<c:v>([^<]+)<\/c:v>/g)].map((m) => Number(m[1]));
      if (
        foundVals.length === expectedVals.length &&
        foundVals.every((fv, i) => Math.abs(fv - expectedVals[i]) < 1e-4)
      ) {
        matchedKey = cf;
        break;
      }
    }
    if (!matchedKey) continue;
    usedFiles.add(matchedKey);

    let xml = await zip.file(matchedKey).async('string');
    const sz = Math.round((entry.fontSizePt || 9.5) * 100);
    const font = escapeXml(entry.fontFamily || 'Segoe UI');
    const pos = escapeXml(entry.dataLabelPosition || 'outEnd');
    const dlblXml = (entry.values || [])
      .map((v, i) => {
        const txt = escapeXml(formatFrenchChartValue(v, entry.valueFormat));
        const col = escapeXml(entry.labelColors?.[i] || entry.textColor || '1D1D1F');
        const b = entry.labelBold?.[i] ? '1' : '0';
        return (
          `<c:dLbl>` +
          `<c:idx val="${i}"/>` +
          `<c:tx><c:rich><a:bodyPr/><a:lstStyle/><a:p>` +
          `<a:pPr><a:defRPr sz="${sz}" b="${b}"><a:solidFill><a:srgbClr val="${col}"/></a:solidFill><a:latin typeface="${font}"/></a:defRPr></a:pPr>` +
          `<a:r><a:rPr lang="fr-FR" sz="${sz}" b="${b}"><a:solidFill><a:srgbClr val="${col}"/></a:solidFill><a:latin typeface="${font}"/></a:rPr><a:t>${txt}</a:t></a:r>` +
          `</a:p></c:rich></c:tx>` +
          `<c:dLblPos val="${pos}"/>` +
          `<c:showLegendKey val="0"/><c:showVal val="0"/><c:showCatName val="0"/><c:showSerName val="0"/><c:showPercent val="0"/><c:showBubbleSize val="0"/>` +
          `</c:dLbl>`
        );
      })
      .join('');

    if (xml.includes('<c:dLbls>')) {
      xml = xml.replace(/<c:dLbl>[\s\S]*?<\/c:dLbl>/g, '');
      xml = xml.replace('<c:dLbls>', `<c:dLbls>${dlblXml}`);
      xml = xml.replace(/<c:showLegendKey val="1"\s*\/>/g, '<c:showLegendKey val="0"/>');
      zip.file(matchedKey, xml);
      patchedCount += 1;
    }
  }

  if (patchedCount > 0) {
    const outBuf = await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' });
    fs.writeFileSync(pptxPath, outBuf);
  }
  return patchedCount;
}

function resolveAutoVersionPath(absOut) {
  const dir = path.dirname(absOut);
  const ext = path.extname(absOut);
  const stem = path.basename(absOut, ext).replace(/_v\d+$/, '');
  for (let n = 2; n <= 99; n++) {
    const cand = path.join(dir, `${stem}_v${n}${ext}`);
    if (!fs.existsSync(cand)) return cand;
  }
  return path.join(dir, `${stem}_${Date.now()}${ext}`);
}

export async function buildDeck(specPath, outputPath, explicitBriefOrOpts = null) {
  const optsObj = typeof explicitBriefOrOpts === 'object' && explicitBriefOrOpts !== null
    ? explicitBriefOrOpts
    : { briefPath: explicitBriefOrOpts, autoVersion: false };
  const explicitBriefPath = optsObj.briefPath || null;
  const autoVersion = Boolean(optsObj.autoVersion);

  const absSpec = path.resolve(specPath);
  let absOut = path.resolve(outputPath);
  const baseDir = path.dirname(absSpec);
  const spec = JSON.parse(fs.readFileSync(absSpec, 'utf8'));
  const baseTokens = loadTokens();

  if (!spec.meta || !Array.isArray(spec.slides) || spec.slides.length === 0) {
    throw new Error('Invalid deck.json: missing meta or non-empty slides array.');
  }

  // Normalize meta.presenters[] <-> meta.author for seamless team/binome support (v5.1)
  if (Array.isArray(spec.meta.presenters) && spec.meta.presenters.length > 0 && !spec.meta.author) {
    spec.meta.author = spec.meta.presenters.join(' & ');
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

  const chartRegistry = [];
  let visibleIdx = 0;
  for (let idx = 0; idx < totalSlides; idx++) {
    const slideData = spec.slides[idx];
    const unnumbered = isUnnumberedSlide(slideData);
    if (!unnumbered) visibleIdx += 1;
    const slideTokens = resolveSlideTokens(baseTokens, theme, brief, slideData);
    slideTokens._chartRegistry = chartRegistry;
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
  let versionedFromLock = false;
  try {
    await pptx.writeFile({ fileName: absOut });
  } catch (err) {
    const isLocked = err && (err.code === 'EBUSY' || err.code === 'EPERM' || /EBUSY|locked/i.test(err.message || ''));
    if (isLocked && autoVersion) {
      absOut = resolveAutoVersionPath(absOut);
      await pptx.writeFile({ fileName: absOut });
      versionedFromLock = true;
    } else if (isLocked) {
      throw new Error(
        `Target file is locked (likely open in PowerPoint): ${absOut}. Close it or pass --auto-version to write a versioned copy cleanly.`
      );
    } else {
      throw err;
    }
  }

  const frenchChartsPatched = await polishFrenchChartsInPptx(absOut, chartRegistry);
  return { outputPath: absOut, slideCount: totalSlides, theme: theme.id, frenchChartsPatched, versionedFromLock };
}

// CLI execution (supports both positional <deck> <out> and --deck <deck> --out <out> [--brief <brief>] [--auto-version])
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  if (args.includes('--help') || args.includes('-h')) {
    console.log('Visual Studio v5.1 — build-deck.mjs');
    console.log('Usage: node scripts/build-deck.mjs <deck.json> <output.pptx> [--brief <project-design-brief.json>] [--auto-version]');
    process.exit(0);
  }
  const getFlag = (f) => {
    const i = args.indexOf(f);
    return i >= 0 ? args[i + 1] : null;
  };
  const specArg = getFlag('--deck') || (!args[0]?.startsWith('--') ? args[0] : null);
  const outArg = getFlag('--out') || (!args[1]?.startsWith('--') ? args[1] : null);
  const briefArg = getFlag('--brief');
  const autoVersion = args.includes('--auto-version');
  if (!specArg || !outArg) {
    console.error('Usage: node scripts/build-deck.mjs <deck.json> <output.pptx> [--brief <project-design-brief.json>] [--auto-version]');
    process.exit(1);
  }
  buildDeck(specArg, outArg, { briefPath: briefArg, autoVersion })
    .then((res) => {
      const extra = [];
      if (res.frenchChartsPatched > 0) extra.push(`fr-charts=${res.frenchChartsPatched}`);
      if (res.versionedFromLock) extra.push('auto-versioned from locked target');
      const suffix = extra.length ? ` [${extra.join(', ')}]` : '';
      console.log(`Built ${res.slideCount} slides (theme=${res.theme})${suffix} -> ${res.outputPath}`);
    })
    .catch((err) => {
      console.error('Build failed:', err.message);
      process.exit(1);
    });
}
