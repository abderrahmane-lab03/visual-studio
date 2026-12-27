import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import PptxGenJS from 'pptxgenjs';
import { PATTERNS, PATTERN_NAMES } from '../templates/slide-patterns/index.mjs';
import { loadTokens, buildDeck } from '../scripts/build-deck.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const SKILL_ROOT = path.resolve(__dirname, '..');

test('All 16 mandatory slide patterns + Plan (17) + Thank-You (18) are registered', () => {
  assert.equal(PATTERN_NAMES.length, 18);
  for (let i = 1; i <= 18; i++) {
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
