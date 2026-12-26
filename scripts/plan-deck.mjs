#!/usr/bin/env node
/**
 * Visual Studio (v2.1) — Design Intelligence & Theme-Driven Brief Planner
 * Selects a distinct theme archetype + pacing rhythm per domain (avoiding prior-project theme reuse),
 * evaluates 2 composition concepts for key slides, and outputs project-design-brief.json.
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
    visual_direction: 'High-contrast industrial energy audit: dramatic dark opener/climax KPI slides alternating with crisp white H(Q) throttling-loss plots and dark-vs-light baseline/optimized splits.',
    preferred_visuals: ['H(Q) throttling loss diagnostic plot', 'contrast dark-vs-light comparison band', 'giant ROI statement climax', 'borderless editorial options'],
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
    default_theme: 'studio-dark',
    alt_theme: 'swiss-editorial',
    visual_direction: 'Dark engineering studio: obsidian canvas spotlighting luminous CAD geometry, FEA stress contours, load-path schematics, and semantic Margin-of-Safety readouts.',
    preferred_visuals: ['full-bleed dark CAD/FEA hero', 'load-path SVG', 'asymmetric MoS breakdown'],
    accent_focus: { primary: '#38BDF8', secondary: '#2DD4BF', positive: '#34D399', alert: '#FB7185', caution: '#FBBF24' },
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
    layout_strategy: {
      slide_count: slides.length,
      unique_compositions: uniqueCompositions,
      custom_slide_count: slides.filter((s) => s.pattern === 'custom').length,
      consecutive_pattern_repeats: consecutiveRepeats,
      no_layout_inheritance: true,
    },
    reference_sources: [spec.meta?.provenanceFile || 'provenance.json'],
    constraints: [
      'Editable 16:9 PowerPoint (13.333 x 7.5 in)',
      'Light canvas only (zero dark slide backgrounds)',
      'Native bar-by-bar ByCategory chart animations + manual click-only reveals',
      'Zero visible internal provenance meta-tags on slides',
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
