import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import PptxGenJS from 'pptxgenjs';
import { PATTERNS, PATTERN_NAMES } from '../templates/slide-patterns/index.mjs';
import { loadTokens, buildDeck, prepareNativeChart } from '../scripts/build-deck.mjs';
import { addMorphProgressBar, addJumpButton } from '../templates/layout-primitives.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const SKILL_ROOT = path.resolve(__dirname, '..');

test('All 19 slide patterns (01-16 + Plan 17 + Thank-You 18 + Dual-Donut 19) are registered', () => {
  assert.equal(PATTERN_NAMES.length, 19);
  for (let i = 1; i <= 19; i++) {
    const prefix = String(i).padStart(2, '0') + '-';
    assert.ok(
      PATTERN_NAMES.some((n) => n.startsWith(prefix)),
      `Missing pattern starting with ${prefix}`
    );
  }
});

test('Design tokens define 16:9 widescreen and zero drop shadows', () => {
  const tokens = loadTokens();
  assert.equal(tokens.meta.slideWidthIn, 13.333);
  assert.equal(tokens.meta.slideHeightIn, 7.5);
  assert.equal(tokens.surfaces.dropShadow, false);
  assert.ok(tokens.colors.canvas);
  assert.ok(tokens.colors.accentPrimary);
});

test('Every one of the 16 slide patterns renders without throwing', async () => {
  const tokens = loadTokens();
  const pptx = new PptxGenJS();
  pptx.defineLayout({ name: 'TEST_16_9', width: 13.333, height: 7.5 });
  pptx.layout = 'TEST_16_9';

  const baseDir = path.join(SKILL_ROOT, 'examples', 'nrel-5mw-dfig');
  PATTERN_NAMES.forEach((name, idx) => {
    const slide = pptx.addSlide();
    const render = PATTERNS[name];
    render(
      slide,
      {
        id: `test-${name}`,
        pattern: name,
        kicker: `TEST / ${name}`,
        title: `Test Slide for ${name}`,
        footerSource: 'Unit test provenance [CALCULATED]',
        notes: 'Automated pattern verification slide with substantive speaker notes.',
        props: {},
      },
      { tokens, baseDir, slideIndex: idx + 1, totalSlides: 16, meta: { title: 'Test' } }
    );
  });

  const tmpFile = path.join(os.tmpdir(), `vs-all-16-patterns-${Date.now()}.pptx`);
  await pptx.writeFile({ fileName: tmpFile });
  assert.ok(fs.existsSync(tmpFile));
  assert.ok(fs.statSync(tmpFile).size > 20000);
  fs.unlinkSync(tmpFile);
});

test('NREL 5 MW DFIG deck.json matches required schema fields, has Plan on Slide 2, and ends on Conclusion', () => {
  const specPath = path.join(SKILL_ROOT, 'examples', 'nrel-5mw-dfig', 'deck.json');
  const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
  assert.equal(spec.meta.language, 'fr');
  assert.equal(spec.slides.length, 10);
  assert.equal(spec.slides[0].pattern, '01-title');
  assert.equal(spec.slides[1].pattern, '17-plan');
  assert.equal(spec.slides[spec.slides.length - 1].pattern, '15-conclusion-next-steps');
  spec.slides.forEach((s, i) => {
    assert.ok(PATTERNS[s.pattern], `Slide ${i + 1} uses unknown pattern ${s.pattern}`);
    assert.ok(s.notes && s.notes.length >= 40, `Slide ${i + 1} missing substantive notes`);
  });
});

test('buildDeck produces a valid editable .pptx for NREL 5 MW DFIG (isolated in tmpdir)', async () => {
  const specPath = path.join(SKILL_ROOT, 'examples', 'nrel-5mw-dfig', 'deck.json');
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'vs-test-'));
  try {
    const outPath = path.join(tmpDir, 'NREL-5MW-DFIG-Demo.pptx');
    const res = await buildDeck(specPath, outPath);
    assert.equal(res.slideCount, 10);
    assert.ok(fs.existsSync(outPath));
    assert.ok(fs.statSync(outPath).size > 20000);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});

test('Reserved user-sourced imageSlot renders cleanly on visual patterns', async () => {
  const tokens = loadTokens();
  const pptx = new PptxGenJS();
  pptx.defineLayout({ name: 'SLOT_16_9', width: 13.333, height: 7.5 });
  pptx.layout = 'SLOT_16_9';
  const baseDir = path.join(SKILL_ROOT, 'examples', 'nrel-5mw-dfig');

  for (const pat of ['01-title', '03-hero-visual', '07-bento-overview', '08-methodology-assumptions', '12-industrial-case-study']) {
    const slide = pptx.addSlide();
    PATTERNS[pat](
      slide,
      {
        id: `slot-${pat}`,
        pattern: pat,
        title: `Slot Test ${pat}`,
        notes: 'Substantive speaker note explaining which real photo or CAD image the user should insert.',
        props: {
          imageSlot: {
            title: 'Photo réelle de la nacelle NREL 5 MW',
            searchHint: 'NREL 5MW offshore wind turbine nacelle CAD',
            ratio: '4:3 · ≥ 1200 px',
          },
        },
      },
      { tokens, baseDir, slideIndex: 1, totalSlides: 5, meta: { title: 'Slot Test' } }
    );
  }
  const tmpFile = path.join(os.tmpdir(), `vs-image-slot-${Date.now()}.pptx`);
  await pptx.writeFile({ fileName: tmpFile });
  assert.ok(fs.existsSync(tmpFile));
  fs.unlinkSync(tmpFile);
});

test('addMorphProgressBar emits !!nav_cursor (2 pt) gliding across sections & addJumpButton enforces zero underline', async () => {
  const tokens = loadTokens();
  const pptx = new PptxGenJS();
  pptx.defineLayout({ name: 'MORPH_16_9', width: 13.333, height: 7.5 });
  pptx.layout = 'MORPH_16_9';

  const s1 = pptx.addSlide();
  const bar1 = addMorphProgressBar(s1, { sectionIndex: 1, totalSections: 4 }, tokens);
  const s2 = pptx.addSlide();
  const bar2 = addMorphProgressBar(s2, { sectionIndex: 2, totalSections: 4 }, tokens);
  addJumpButton(s2, { label: 'Annexe A1 →', targetSlide: 1, tone: 'primary' }, tokens);

  assert.equal(bar1.morphId, '!!nav_cursor');
  assert.equal(bar2.morphId, '!!nav_cursor');
  assert.ok(Math.abs(bar1.h - 2 / 72) < 0.002, `Expected 2 pt (~0.0278 in) height, got ${bar1.h}`);
  assert.equal(bar1.x, 0);
  assert.ok(bar2.x > bar1.x, 'Expected !!nav_cursor to glide right on section 2');

  const tmpFile = path.join(os.tmpdir(), `vs-morph-bar-${Date.now()}.pptx`);
  await pptx.writeFile({ fileName: tmpFile });
  assert.ok(fs.existsSync(tmpFile));
  fs.unlinkSync(tmpFile);
});

test('prepareNativeChart enforces v4.3 defaults (showLegendKey=false, valAxisMinVal=0, FR formatting, stacked <3% mask, dominant bar)', () => {
  const tokens = loadTokens();
  const box = { x: 0.65, y: 1.5, w: 6.0, h: 3.5 };

  // 1. Positive comparative chart with dominant highlight & French formatting
  const comp = prepareNativeChart(
    {
      title: 'Puissance par poste',
      labels: ['Pompage', 'CVC', 'Éclairage'],
      values: [1656.4, 420.2, 180.0],
      valueFormat: '#,##0.0',
      highlightDominant: true,
    },
    box,
    tokens,
    { lang: 'fr' }
  );
  assert.equal(comp.options.showLegendKey, false);
  assert.equal(comp.options.valAxisMinVal, 0);
  assert.equal(comp.options.dataLabelFormatCode, '# ##0,0');
  assert.equal(comp.options.valAxisLabelFormatCode, '# ##0');
  assert.equal(comp.options.varyColors, true);
  assert.equal(comp.options.chartColors[0], tokens.colors.accentPrimary);
  assert.equal(comp.options.chartColors[1], tokens.colors.semanticBaseline);

  // 2. Negative values must NOT force valAxisMinVal = 0
  const neg = prepareNativeChart(
    { labels: ['Été', 'Hiver'], values: [45, -18] },
    box,
    tokens,
    { lang: 'fr' }
  );
  assert.equal(neg.options.valAxisMinVal, undefined);

  // 3. Stacked chart masks 0 and < 3% thin segments
  const stacked = prepareNativeChart(
    {
      barGrouping: 'stacked',
      series: [
        { name: 'Base', labels: ['A', 'B'], values: [98, 50] },
        { name: 'Micro', labels: ['A', 'B'], values: [2, 0] },
      ],
    },
    box,
    tokens,
    { lang: 'fr' }
  );
  assert.equal(stacked.options.showLegendKey, false);
  assert.ok(stacked.suppressedPoints.length >= 2, 'Expected 0 and <3% segments to be flagged for suppression');
  assert.ok(stacked.options.dataLabelFormatCode.startsWith('[>='), 'Expected OOXML threshold format suppressing tiny/zero labels');
});

test('templates/user-defaults.json is valid JSON with all required v4.5 Mode Titre Seul fields', () => {
  const defaultsPath = path.join(SKILL_ROOT, 'templates', 'user-defaults.json');
  assert.ok(fs.existsSync(defaultsPath), 'Missing templates/user-defaults.json');
  const cfg = JSON.parse(fs.readFileSync(defaultsPath, 'utf8'));

  assert.equal(cfg.default_language, 'auto');
  assert.equal(cfg.default_mode, 'academic-defense');
  assert.equal(cfg.default_duration_minutes, 15);
  assert.equal(cfg.default_output_root, 'examples');
  assert.equal(cfg.always_light_canvas, true);
  assert.equal(cfg.title_style, 'short-objective-nominal');
  assert.equal(cfg.morph_continuity, true);
  assert.equal(cfg.include_hidden_annexes, 'auto');

  assert.ok(cfg.academic_profile && typeof cfg.academic_profile === 'object');
  for (const key of ['university', 'school', 'department', 'program', 'default_presenter', 'academic_year']) {
    assert.ok(
      typeof cfg.academic_profile[key] === 'string' && cfg.academic_profile[key].trim().length > 0,
      `Missing or empty academic_profile.${key}`
    );
  }
});

test('v5.0 patterns (19-dual-donut, 17-plan timeline, 15-conclusion airy, 18-thank-you annexPills) build cleanly via buildDeck', async () => {
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'vs-v5-'));
  try {
    const specPath = path.join(tmpDir, 'deck-v5.json');
    const outPath = path.join(tmpDir, 'deck-v5.pptx');
    const spec = {
      meta: {
        title: 'Étude CVC Chambre Isolement',
        language: 'fr',
        author: 'Test Ingénieur',
        mode: 'academic-defense',
        requirePlan: true,
      },
      slides: [
        {
          id: 's01',
          pattern: '01-title',
          title: 'Dimensionnement CVC hospitalier',
          notes: 'Présentation générale du dimensionnement aéraulique et thermique.',
        },
        {
          id: 's02',
          pattern: '17-plan',
          title: 'Feuille de route',
          notes: 'Quatre grandes étapes connectées pour structurer la soutenance.',
          props: {
            layout: 'timeline',
            framingNote: 'Objectif : dimensionner la CTA 100 % air neuf à pression négative.',
            sections: [
              { title: 'Contexte', detail: 'Climat côtier', tone: 'primary' },
              { title: 'Confinement', detail: 'Cascade −15 Pa', tone: 'teal' },
              { title: 'Bilan HAP', detail: 'Donuts & psycho', tone: 'caution' },
              { title: 'Conclusion', detail: 'Sélection CTA', tone: 'positive' },
            ],
          },
        },
        {
          id: 's03',
          pattern: '19-dual-donut',
          title: 'Part de l’air neuf',
          keyIdea: "L'air neuf écrase tout : 70 % en été, 96 % en hiver.",
          clickScript: {
            keyIdea: "L'air neuf écrase tout : 70 % en été, 96 % en hiver.",
            onScreen: 'Donuts été vs hiver',
            intro: 'Voici la comparaison directe entre les deux régimes.',
            clicks: [{ num: 1, label: 'Synthèse air neuf', text: 'En hiver, 96 % de la charge vient du dehors.' }],
          },
          notes: 'Notes de secours pour validation schéma sur les deux régimes.',
          props: {
            panels: [
              {
                title: "Régime d'été (15h)",
                badge: 'Total : 4,4 kW',
                tone: 'primary',
                centerValue: '70 %',
                centerLabel: 'Air neuf',
                slices: [
                  { label: 'Air neuf sensible', value: 1656, color: '0B5CAD', detail: '1 656 W (38 %)' },
                  { label: 'Air neuf latent', value: 1403, color: '3B82F6', detail: '1 403 W (32 %)' },
                  { label: 'Zone Z01', value: 1090, color: '0D9488', detail: '1 090 W (25 %)' },
                  { label: 'Ventilateur', value: 204, color: 'C2410C', detail: '204 W (5 %)' },
                ],
              },
              {
                title: "Régime d'hiver",
                badge: 'Total : 7,1 kW',
                tone: 'teal',
                centerValue: '96 %',
                centerLabel: 'Air neuf',
                slices: [
                  { label: 'Air neuf sensible', value: 4080, color: '0B5CAD', detail: '4 080 W (58 %)' },
                  { label: 'Air neuf latent', value: 2702, color: '3B82F6', detail: '2 702 W (38 %)' },
                  { label: 'Zone Z01 net', value: 292, color: '0D9488', detail: '292 W (4 %)' },
                ],
              },
            ],
            takeaway: "L'air neuf hygiénique (222 L/s) gouverne entièrement la CTA.",
          },
        },
        {
          id: 's04',
          pattern: '15-conclusion-next-steps',
          title: 'Conclusion et perspectives',
          notes: 'Synthèse aérée des équipements sélectionnés avec valeurs brutes HAP transparentes.',
          props: {
            kpiStrip: [
              { value: '~7 kW', label: 'Groupe eau glacée', sourceNote: 'Calcul HAP : 6,2 kW (+10–15 %)', tone: 'primary' },
              { value: '~5 kW', label: 'Batterie chaude', sourceNote: 'Calcul HAP : 4,3 kW (+10–15 %)', tone: 'caution' },
              { value: '2,5–3 kW', label: 'Post-chauffage', sourceNote: 'Calcul HAP : 2,3 kW', tone: 'negative' },
              { value: '4 kg/h', label: 'Humidificateur', sourceNote: 'Calcul HAP : 3,96 kg/h', tone: 'teal' },
            ],
            pillars: [
              { title: 'Sécurité biologique', sentence: 'Cascade −15 Pa garantie par 100 % air neuf et extraction BIBO.', tone: 'primary' },
              { title: 'Prédominance air neuf', sentence: 'Le renouvellement représente 70 % de la charge été et 96 % en hiver.', tone: 'caution' },
              { title: 'Piste éco-énergétique', sentence: 'Boucle eau glycolée sans contact air/air pour récupérer l’énergie.', tone: 'positive' },
            ],
          },
        },
        {
          id: 's05-merci',
          pattern: '18-thank-you',
          unnumbered: true,
          title: 'Merci pour votre attention',
          subtitle: 'Questions & échanges',
          notes: 'Slide finale épurée portant les pilules d’annexes Morph.',
          props: {
            annexPills: [
              { label: 'Annexe A1 · Horaire', targetId: 'a01', morphId: '!!annex_1', tone: 'primary' },
            ],
          },
        },
        {
          id: 'a01',
          pattern: '04-hero-kpi',
          hidden: true,
          title: 'Profil horaire',
          notes: 'Annexe masquée de profil horaire pour questions du jury.',
          props: { value: '6,2 kW', label: 'Pic horaire 15h' },
        },
      ],
    };
    fs.writeFileSync(specPath, JSON.stringify(spec, null, 2), 'utf8');
    const res = await buildDeck(specPath, outPath);
    assert.equal(res.slideCount, 6);
    assert.ok(fs.existsSync(outPath));
    assert.ok(fs.statSync(outPath).size > 25000);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});

test('v5.1 features: barColors[], locale-proof French chart commas, and meta.presenters[] / meta.supervisor auto-cover', async () => {
  const JSZip = (await import('jszip')).default;
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'vs-v51-'));
  try {
    const customJs = path.join(tmpDir, 'custom-slides.mjs');
    fs.writeFileSync(
      customJs,
      `export function frChartSlide(slide, data, ctx) {
        ctx.primitives.addNativeChart(
          slide,
          {
            labels: ['Attention au détail', 'Maîtrise technique', 'Éthique du travail', 'Résolution'],
            values: [65.9, 73.2, 73.2, 88.3],
            barDir: 'bar',
            barColors: ['#0F766E', '#57534E', '#059669', '#0369A1'],
            labelColors: ['#1C1917', '#57534E', '#059669', '#0369A1'],
            labelBold: [false, true, true, true],
            valueFormat: '0.0" %"',
            minVal: 0,
            maxVal: 100
          },
          { x: 0.8, y: 1.7, w: 7.0, h: 4.5 },
          ctx.tokens,
          { lang: 'fr' }
        );
      }\n`,
      'utf8'
    );
    const specPath = path.join(tmpDir, 'deck-v51.json');
    const outPath = path.join(tmpDir, 'deck-v51.pptx');
    fs.writeFileSync(
      specPath,
      JSON.stringify({
        meta: {
          title: 'Aptitudes professionnelles v5.1',
          language: 'fr',
          presenters: ['Abderrahmane El Haimar', 'Ilyas Eddafir'],
          supervisor: 'Pr. Hlimi Mohamed',
          module: 'Compétences professionnelles',
          academicYear: '2026–2027',
          mode: 'academic-defense',
          requirePlan: false,
        },
        slides: [
          { id: 's01', pattern: '01-title', title: 'Aptitudes professionnelles', notes: 'Couverture académique avec binôme et encadrant.' },
          { id: 's02', pattern: 'custom', renderer: 'frChartSlide', title: 'Qualités clés NACE 2025', notes: 'Graphique horizontal NACE 2025 avec virgules françaises garanties.' },
          { id: 's03', pattern: '18-thank-you', unnumbered: true, title: 'Merci pour votre attention', notes: 'Clôture avec signature automatique du binôme.' },
        ],
      }),
      'utf8'
    );

    const res = await buildDeck(specPath, outPath);
    assert.equal(res.frenchChartsPatched, 1);
    const zip = await JSZip.loadAsync(fs.readFileSync(outPath));
    const chartPath = Object.keys(zip.files).find((k) => /^ppt\/charts\/chart\d+\.xml$/.test(k));
    assert.ok(chartPath, 'Expected a native chart XML inside built .pptx');
    const chartXml = await zip.file(chartPath).async('string');
    assert.ok(chartXml.includes('<a:t>88,3 %</a:t>'), 'Expected locale-proof French comma 88,3 % in chart1.xml');
    assert.ok(chartXml.includes('<a:t>73,2 %</a:t>'), 'Expected locale-proof French comma 73,2 % in chart1.xml');
    assert.ok(!chartXml.includes('88.3 %'), 'English dot percentage must not appear in French chart labels');
    const s1Xml = await zip.file('ppt/slides/slide1.xml').async('string');
    assert.ok(s1Xml.includes('Pr. Hlimi Mohamed'), 'Expected auto-populated supervisor on Slide 1');
    assert.ok(s1Xml.includes('Ilyas Eddafir'), 'Expected auto-populated co-presenter on Slide 1');
    const s3Xml = await zip.file('ppt/slides/slide3.xml').async('string');
    assert.ok(s3Xml.includes('Abderrahmane El Haimar &amp; Ilyas Eddafir'), 'Expected joined binôme signature on Slide 18-thank-you');
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});
