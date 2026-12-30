import * as p01 from './01-title.mjs';
import * as p02 from './02-problem-statement.mjs';
import * as p03 from './03-hero-visual.mjs';
import * as p04 from './04-hero-kpi.mjs';
import * as p05 from './05-governing-equation.mjs';
import * as p06 from './06-baseline-vs-optimized.mjs';
import * as p07 from './07-bento-overview.mjs';
import * as p08 from './08-methodology-assumptions.mjs';
import * as p09 from './09-validation-verification.mjs';
import * as p10 from './10-results-dashboard.mjs';
import * as p11 from './11-sensitivity-analysis.mjs';
import * as p12 from './12-industrial-case-study.mjs';
import * as p13 from './13-limitations-uncertainty.mjs';
import * as p14 from './14-recommendations.mjs';
import * as p15 from './15-conclusion-next-steps.mjs';
import * as p16 from './16-references-provenance.mjs';
import * as p17 from './17-plan.mjs';
import * as p18 from './18-thank-you.mjs';
import * as p19 from './19-dual-donut.mjs';

export const PATTERNS = {
  '01-title': p01.render,
  '02-problem-statement': p02.render,
  '03-hero-visual': p03.render,
  '04-hero-kpi': p04.render,
  '05-governing-equation': p05.render,
  '06-baseline-vs-optimized': p06.render,
  '07-bento-overview': p07.render,
  '08-methodology-assumptions': p08.render,
  '09-validation-verification': p09.render,
  '10-results-dashboard': p10.render,
  '11-sensitivity-analysis': p11.render,
  '12-industrial-case-study': p12.render,
  '13-limitations-uncertainty': p13.render,
  '14-recommendations': p14.render,
  '15-conclusion-next-steps': p15.render,
  '16-references-provenance': p16.render,
  '17-plan': p17.render,
  '18-thank-you': p18.render,
  '19-dual-donut': p19.render,
};

export const PATTERN_NAMES = Object.keys(PATTERNS);
