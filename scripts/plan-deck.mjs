#!/usr/bin/env node
/**
 * Visual Studio (v4.4) — Design Intelligence, Morph Continuity & Theme-Driven Brief Planner
 * Selects a distinct theme archetype + pacing rhythm per domain (avoiding prior-project theme reuse),
 * identifies shared Morph visual pivots (!!) across consecutive slides, and outputs project-design-brief.json.
 *
 * Usage:
 *   node scripts/plan-deck.mjs --deck <deck.json> --out <project-design-brief.json> [--theme <id>] [--avoid-theme <id>]
 */
import fs from 'node:fs';
import path from 'node:path';

const DOMAIN_DIRECTIONS = {
  'wind-energy': {
    default_theme: 'keynote-light',
    alt_theme: 'scientific-monograph',
    visual_direction: 'Aerodynamic flow clarity, scaled rotor geometry, parametric Cp(lambda, beta) curves, and clean DFIG power-split schematics.',
    preferred_visuals: ['scaled turbine elevation', 'parametric Matplotlib curves', 'editable power-split block diagram', 'steady-state comparison bars'],
    accent_focus: { primary: '#0071E3', secondary: '#0A7E8C', positive: '#1D8348', alert: '#C93B3B', caution: '#B76E00' },
  },
  pumping: {
    default_theme: 'industrial-contrast',
    alt_theme: 'swiss-editorial',
    visual_direction: 'Crisp warm-alabaster industrial energy audit: clean light-canvas opener and giant KPI climax alternating with sharp H(Q) throttling-loss plots and tonal before/after comparison splits.',
    preferred_visuals: ['H(Q) throttling loss diagnostic plot', 'tonal before-vs-after comparison band', 'giant ROI statement climax', 'borderless editorial options'],
    accent_focus: { primary: '#0284C7', secondary: '#0F766E', positive: '#059669', alert: '#DC2626', caution: '#D97706' },
  },
  hvac: {
    default_theme: 'swiss-editorial',
    alt_theme: 'industrial-contrast',
    visual_direction: 'Swiss editorial precision: thermal load zoning, psychrometric pathways, air/chilled-water loop schematics, and seasonal energy balance charts.',
    preferred_visuals: ['HVAC loop SVG', 'psychrometric/load profile plots', 'editorial columns'],
    accent_focus: { primary: '#0284C7', secondary: '#0F766E', positive: '#15803D', alert: '#D92B2B', caution: '#B45309' },
  },
  mechanical: {
    default_theme: 'studio-light',
    alt_theme: 'swiss-editorial',
    visual_direction: 'Clean pearl-light engineering studio: luminous light-slate canvas spotlighting high-contrast CAD geometry, FEA stress contours, load-path schematics, and semantic Margin-of-Safety readouts.',
    preferred_visuals: ['clean light-framed CAD/FEA hero', 'load-path SVG', 'asymmetric MoS breakdown'],
    accent_focus: { primary: '#0284C7', secondary: '#0F766E', positive: '#059669', alert: '#DC2626', caution: '#D97706' },
  },
  'soft-skills': {
    default_theme: 'industrial-contrast',
    alt_theme: 'swiss-editorial',
    visual_direction: 'Warm Alabaster editorial clarity grounded in engineering practice: 3-ring alignment Venn, 2x2 competency audit matrix, Dual-Donut benchmarks (WEF / 70-20-10), native horizontal NACE bar chart, PDCA continuous excellence loop, and @click1_/@click2_ interactive classroom scenario discussions.',
    preferred_visuals: ['3-ring alignment Venn (300 DPI)', '2x2 competency audit matrix', 'Dual-Donut WEF + 70-20-10', 'horizontal NACE bar chart', 'PDCA/Kaizen loop', 'interactive @click1_ scenario debate'],
    accent_focus: { primary: '#0369A1', secondary: '#0F766E', positive: '#059669', alert: '#DC2626', caution: '#C2410C' },
  },
  general: {
    default_theme: 'scientific-monograph',
    alt_theme: 'keynote-light',
    visual_direction: 'Evidence-first Apple Keynote restraint with NASA-grade system diagrams and MIT-grade quantitative plots.',
    preferred_visuals: ['system architecture SVG', 'quantitative Matplotlib plots', 'annotated canvas'],
    accent_focus: { primary: '#3730A3', secondary: '#0F766E', positive: '#15803D', alert: '#B91C1C', caution: '#B45309' },
  },
};

function inferDomain(spec, explicitDomain) {
  if (explicitDomain && DOMAIN_DIRECTIONS[explicitDomain]) return explicitDomain;
  const hay = `${spec.meta?.title || ''} ${spec.meta?.subtitle || ''}`.toLowerCase();
  if (/éolien|wind|nrel|dfig|mada/.test(hay)) return 'wind-energy';
  if (/pomp|hydraul|débit|hmt|y-12/.test(hay)) return 'pumping';
  if (/cvc|hvac|climat|thermique|chambre/.test(hay)) return 'hvac';
  if (/fuselage|fea|cad|cao|structure|mécanique|moteur|rsce/.test(hay)) return 'mechanical';
  if (/aptitude|soft\s*skill|intégrit|éthique|leadership|communication|compétence|management|excellence\s+au\s+travail|professionnel/.test(hay)) return 'soft-skills';
  return 'general';
}

export function generateDesignBrief(specPath, outPath, opts = {}) {
  const hasDeck = Boolean(specPath && fs.existsSync(path.resolve(specPath)));
  const absSpec = hasDeck ? path.resolve(specPath) : null;
  const spec = hasDeck ? JSON.parse(fs.readFileSync(absSpec, 'utf8')) : {
    meta: {
      title: opts.title || 'Untitled Engineering Presentation',
      mode: opts.mode || 'academic-defense',
      theme: opts.theme || null,
    },
    slides: [],
  };
  const domain = inferDomain(spec, opts.domain);
  const preset = DOMAIN_DIRECTIONS[domain] || DOMAIN_DIRECTIONS.general;
  const slides = spec.slides || [];

  // Resolve --avoid-theme whether it's a theme ID or path to a prior project-design-brief.json
  let avoidTheme = opts.avoidTheme || null;
  if (avoidTheme && fs.existsSync(avoidTheme)) {
    try {
      avoidTheme = JSON.parse(fs.readFileSync(avoidTheme, 'utf8')).theme_archetype || avoidTheme;
    } catch {}
  }

  let themeArchetype = opts.theme || spec.meta?.theme || preset.default_theme;
  if (avoidTheme && themeArchetype === avoidTheme) {
    themeArchetype = preset.alt_theme;
  }

  const consecutiveRepeats = [];
  for (let i = 1; i < slides.length; i++) {
    const a = slides[i - 1].pattern === 'custom' ? `custom:${slides[i - 1].renderer}` : slides[i - 1].pattern;
    const b = slides[i].pattern === 'custom' ? `custom:${slides[i].renderer}` : slides[i].pattern;
    if (a === b) {
      consecutiveRepeats.push({ slides: [i, i + 1], pattern: b });
    }
  }

  const uniqueCompositions = [
    ...new Set(slides.map((s) => (s.pattern === 'custom' ? `custom:${s.renderer}` : s.pattern))),
  ];

  // Build storytelling rhythm_map (narrative role + visual density per slide)
  const inferRhythm = (s, idx, total) => {
    const pat = s.pattern || '';
    const rend = (s.renderer || '').toLowerCase();
    const title = (s.title || '').toLowerCase();
    if (idx === 0 || pat === '01-title' || rend.includes('cover')) return { role: 'hook', density: 'visual-hero' };
    if (pat === '17-plan') return { role: 'hook', density: 'balanced-diagram' };
    if (idx === total - 1 || pat === '15-conclusion-next-steps' || rend.includes('conclusion') || rend.includes('roadmap')) return { role: 'synthesis', density: 'balanced-diagram' };
    if (pat === '02-problem-motivation' || rend.includes('problem') || rend.includes('throttl') || /laminage|surdimension|enjeu|probl/.test(title)) return { role: 'tension', density: 'balanced-diagram' };
    if (pat === '04-kpi-hero' || rend.includes('roi') || rend.includes('climax') || rend.includes('hero')) return { role: 'climax', density: 'visual-hero' };
    if (pat === '13-limitations-uncertainty' || /limite|incertitude|risque/.test(title)) return { role: 'nuance', density: 'balanced-diagram' };
    if (pat === '03-hero-visual' || pat === '05-governing-equation' || pat === '08-methodology-assumptions' || pat === '07-bento-overview') return { role: 'mechanism', density: 'balanced-diagram' };
    if (pat === '10-results-dashboard' || pat === '11-sensitivity-analysis' || pat === '06-baseline-vs-optimized' || rend.includes('curve') || rend.includes('waterfall') || rend.includes('before')) return { role: 'evidence', density: 'analytical-dense' };
    return { role: 'evidence', density: 'balanced-diagram' };
  };

  const rhythmMap = slides.map((s, idx) => {
    const r = inferRhythm(s, idx, slides.length);
    return {
      slide: idx + 1,
      role: s.narrativeRole || r.role,
      density: s.visualDensity || r.density,
      composition: s.pattern === 'custom' ? `custom:${s.renderer}` : s.pattern,
    };
  });

  let maxDenseStreak = 0;
  let curDenseStreak = 0;
  for (const item of rhythmMap) {
    if (item.density === 'analytical-dense') {
      curDenseStreak += 1;
      maxDenseStreak = Math.max(maxDenseStreak, curDenseStreak);
    } else {
      curDenseStreak = 0;
    }
  }

  // Automatically identify shared Morph visual pivots (!!) linking consecutive slides
  const morphChain = [];
  for (let i = 1; i < slides.length; i++) {
    const prev = slides[i - 1];
    const cur = slides[i];
    const prevPat = prev.pattern || '';
    const curPat = cur.pattern || '';
    const prevRole = rhythmMap[i - 1]?.role || '';
    const curRole = rhythmMap[i]?.role || '';
    const prevTitle = `${prev.title || ''} ${prev.kicker || ''}`.toLowerCase();
    const curTitle = `${cur.title || ''} ${cur.kicker || ''}`.toLowerCase();

    const pivots = [];
    let transitionRule = null;

    // Continuous section progress cursor on content slides (excluding cover/hidden)
    if (i >= 2 && !cur.hidden && curPat !== '01-title' && curPat !== '18-thank-you') {
      pivots.push('!!nav_cursor');
    }

    // 1. Zoom context -> detail
    if (
      (prevRole === 'hook' && (curRole === 'tension' || curRole === 'mechanism')) ||
      (prevPat === '03-hero-visual' && curPat === '08-methodology-assumptions')
    ) {
      pivots.push('!!context_anchor');
      transitionRule = 'context-zoom';
    }
    // 2. Global view -> decomposition (fixed chart frame)
    if (
      (prevRole === 'mechanism' && curRole === 'evidence') ||
      (prevPat === '10-results-dashboard' && curPat === '11-sensitivity-analysis')
    ) {
      pivots.push('!!chart_frame');
      transitionRule = transitionRule || 'global-to-decomposition';
    }
    // 3. Symmetric comparison A <-> B (summer/winter, before/after)
    if (
      curPat === '06-baseline-vs-optimized' ||
      (/(été|hiver|avant|après|baseline|optimis|scénario\s*a|scénario\s*b)/.test(prevTitle) &&
        /(été|hiver|avant|après|baseline|optimis|scénario\s*a|scénario\s*b)/.test(curTitle))
    ) {
      pivots.push('!!visual_card', '!!step_1', '!!step_2');
      transitionRule = transitionRule || 'symmetric-swap';
    }
    // 4. Quantified problem -> Action lever #1
    if (prevRole === 'tension' && (curRole === 'mechanism' || curRole === 'climax' || curPat === '14-recommendations')) {
      pivots.push('!!problem_kpi');
      transitionRule = transitionRule || 'problem-to-lever';
    }
    // 5. Final condensation: multiple result/recommendation cards -> single conclusion banner
    if (
      (prevPat === '14-recommendations' || prevPat === '10-results-dashboard' || prevRole === 'climax') &&
      (curPat === '15-conclusion-next-steps' || curRole === 'synthesis')
    ) {
      pivots.push('!!condense_1', '!!condense_2', '!!condense_3', '!!condense_4');
      transitionRule = 'final-condensation';
    }
    // 6. Conclusion -> Thank-You: sliding annex buttons
    if (
      (prevPat === '15-conclusion-next-steps' || prevRole === 'synthesis') &&
      (curPat === '18-thank-you' || cur.unnumbered)
    ) {
      pivots.push('!!annex_1', '!!annex_2');
      transitionRule = 'conclusion-to-thankyou';
    }

    if (pivots.length > 0) {
      morphChain.push({
        from_slide: i,
        to_slide: i + 1,
        transition: 'morph',
        duration_sec: 0.75,
        rule: transitionRule || 'section-progress',
        shared_pivots: [...new Set(pivots)],
        max_internal_clicks: 2,
      });
    }
  }

  const brief = {
    project_id: opts.projectId || (absSpec ? path.basename(path.dirname(absSpec)) : 'new-project'),
    project_title: opts.title || spec.meta?.title || 'Untitled Engineering Deck',
    engineering_domain: domain,
    presentation_mode: opts.mode || spec.meta?.mode || 'academic-defense',
    theme_archetype: themeArchetype,
    pacing_rhythm: 'light-tonal-editorial',
    audience: (opts.mode || spec.meta?.mode || 'academic').includes('academic')
      ? 'Academic engineering jury (ENSAH / professors and technical reviewers)'
      : 'Industrial engineering leadership and plant stakeholders',
    visual_direction: preset.visual_direction,
    color_palette: preset.accent_focus,
    typography: {
      primary: 'Segoe UI',
      fallbacks: ['Aptos', 'Segoe UI', 'Inter', 'Calibri'],
      math: 'STIXGeneral / Cambria Math',
      case_policy: 'Grammatical sentence case (no arbitrary ALL CAPS)',
    },
    preferred_visuals: preset.preferred_visuals,
    rhythm_map: rhythmMap,
    morph_policy: {
      transition: 'morph',
      duration_sec: 0.75,
      advance_on_click: true,
      advance_on_time: false,
      max_internal_clicks: 2,
      progress_cursor: '!!nav_cursor',
      pivot_catalog: [
        '!!nav_cursor',
        '!!context_anchor',
        '!!chart_frame',
        '!!visual_card',
        '!!step_1..N',
        '!!problem_kpi',
        '!!condense_1..4',
        '!!annex_1..N',
      ],
    },
    morph_chain: morphChain,
    layout_strategy: {
      slide_count: slides.length,
      unique_compositions: uniqueCompositions,
      custom_slide_count: slides.filter((s) => s.pattern === 'custom').length,
      consecutive_pattern_repeats: consecutiveRepeats,
      max_consecutive_analytical_dense: maxDenseStreak,
      no_layout_inheritance: true,
    },
    reference_sources: [spec.meta?.provenanceFile || 'provenance.json'],
    constraints: [
      'Editable 16:9 PowerPoint (13.333 x 7.5 in)',
      'Light canvas only (zero dark slide backgrounds)',
      'Native bar-by-bar ByCategory chart animations + manual click-only reveals (0-2 clicks max on Morph slides)',
      'Continuous Morph chain (0.75 s) with !!nav_cursor and shared !! visual pivots',
      'Zero visible internal provenance meta-tags or raw filenames in footers',
      'Zero fabricated simulation time-series or unverified measurements',
    ],
  };

  if (outPath) {
    const absOut = path.resolve(outPath);
    fs.mkdirSync(path.dirname(absOut), { recursive: true });
    fs.writeFileSync(absOut, JSON.stringify(brief, null, 2) + '\n', 'utf8');
  }
  return brief;
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'))) {
  const args = process.argv.slice(2);
  const getArg = (flag) => {
    const i = args.indexOf(flag);
    return i >= 0 ? args[i + 1] : null;
  };
  const deckArg = getArg('--deck');
  const outArg = getArg('--out');
  if (!outArg) {
    console.error('Usage: node scripts/plan-deck.mjs --out <project-design-brief.json> [--deck <deck.json>] [--project-id <id>] [--title <title>] [--domain <domain>] [--mode <mode>] [--theme <id>] [--avoid-theme <id|brief.json>]');
    process.exit(1);
  }
  const brief = generateDesignBrief(deckArg, outArg, {
    projectId: getArg('--project-id'),
    title: getArg('--title'),
    domain: getArg('--domain'),
    mode: getArg('--mode'),
    theme: getArg('--theme'),
    avoidTheme: getArg('--avoid-theme'),
  });
  console.log(
    `Generated project-design-brief.json (id=${brief.project_id}, domain=${brief.engineering_domain}, theme=${brief.theme_archetype}, custom=${brief.layout_strategy.custom_slide_count}/${brief.layout_strategy.slide_count}) -> ${path.resolve(outArg)}`
  );
}
