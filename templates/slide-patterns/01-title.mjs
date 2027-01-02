import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { addCard, addPill, addImageFit, addImageSlot } from './_shared.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const SKILL_ROOT = path.resolve(__dirname, '..', '..');

function resolveLogo(relOrAbs, baseDir) {
  if (!relOrAbs) return null;
  if (path.isAbsolute(relOrAbs) && fs.existsSync(relOrAbs)) return relOrAbs;
  const fromBase = path.resolve(baseDir, relOrAbs);
  if (fs.existsSync(fromBase)) return fromBase;
  const fromSkill = path.resolve(SKILL_ROOT, relOrAbs);
  if (fs.existsSync(fromSkill)) return fromSkill;
  return null;
}

/**
 * Pattern 01: Minimalist Academic Defense Cover (UAE/ENSAH header + Title only + Metadata strip)
 * or Industrial Review Cover Slide.
 */
export function render(slide, data, ctx) {
  const { tokens, baseDir } = ctx;
  const { colors, typography, grid, academicHeader = {} } = tokens;
  const p = data.props || {};
  const mode = p.mode || ctx.meta?.mode || 'academic-defense';
  const isAcademic = mode === 'academic' || mode === 'academic-defense';

  slide.background = { color: colors.canvasWhite };

  // Subtle top technical accent bar
  slide.addShape('rect', {
    x: 0,
    y: 0,
    w: tokens.meta.slideWidthIn,
    h: 0.07,
    fill: { color: colors.accentPrimary },
    line: { color: colors.accentPrimary, pt: 0 },
  });

  if (isAcademic) {
    // Official 3-column academic header: UAE logo (left) | Centered 4-line institutional block | ENSAH logo (right)
    const leftLogoPath = resolveLogo(p.leftLogo ?? academicHeader.leftLogo, baseDir);
    const rightLogoPath = resolveLogo(p.rightLogo ?? academicHeader.rightLogo, baseDir);

    if (leftLogoPath) {
      addImageFit(slide, leftLogoPath, { x: 0.35, y: 0.18, w: 2.65, h: 1.06 }, baseDir);
    }
    if (rightLogoPath) {
      addImageFit(slide, rightLogoPath, { x: 11.15, y: 0.22, w: 1.55, h: 0.98 }, baseDir);
    }

    const uni = (p.university || academicHeader.university || 'Université Abdelmalek Essaadi').trim();
    const school = (p.school || academicHeader.school || "École Nationale des Sciences Appliquées d'Al Hoceïma").trim();
    const dept = (p.department || academicHeader.department || 'Département : Génie Civil, Énergétique et Environnement').trim();
    const program = (p.program || academicHeader.program || 'Filière : Génie Énergétique et Énergies Renouvelables').trim();

    // Locked strictly centered 4-line official UAE / ENSAH header (identical centering on every line, zero drift on Filière)
    const headerW = 7.133;
    const headerX = Number(((tokens.meta.slideWidthIn - headerW) / 2).toFixed(3));
    slide.addText(
      [
        { text: uni, options: { fontSize: 13.5, bold: true, color: colors.textPrimary, align: 'center', breakLine: true } },
        { text: school, options: { fontSize: 13.5, bold: true, color: colors.textPrimary, align: 'center', breakLine: true } },
        { text: dept, options: { fontSize: 10.5, italic: true, color: colors.textSecondary, align: 'center', breakLine: true } },
        { text: program, options: { fontSize: 10.5, italic: true, color: colors.textSecondary, align: 'center', breakLine: false } },
      ],
      {
        x: headerX,
        y: 0.19,
        w: headerW,
        h: 1.04,
        fontFace: typography.fontFamily,
        align: 'center',
        valign: 'middle',
        paraSpaceBefore: 0,
        paraSpaceAfter: 2,
        margin: [0, 0, 0, 0],
      }
    );
  } else {
    // Industrial review header variant
    if (p.institution || p.department) {
      slide.addText(p.institution || '', {
        x: grid.marginX,
        y: 0.42,
        w: 8.5,
        h: 0.28,
        fontFace: typography.fontFamily,
        fontSize: 11,
        bold: true,
        color: colors.textPrimary,
        margin: 0,
      });
      if (p.department) {
        slide.addText(p.department, {
          x: grid.marginX,
          y: 0.7,
          w: 8.5,
          h: 0.24,
          fontFace: typography.fontFamily,
          fontSize: 9.5,
          color: colors.textMuted,
          margin: 0,
        });
      }
    }
    if (p.badge) {
      addPill(
        slide,
        p.badge,
        { x: grid.marginX + grid.contentWidth - 2.9, y: 0.44, w: 2.9, h: 0.34, tone: 'teal' },
        tokens
      );
    }
  }

  slide.addShape('line', {
    x: grid.marginX,
    y: 1.34,
    w: grid.contentWidth,
    h: 0,
    line: { color: colors.borderSubtle, pt: 0.75 },
  });

  // Middle zone: Objective & minimalist — ONLY the main title (and optional clean visual or reserved imageSlot)
  const hasVisual = Boolean(p.visualPath || p.imageSlot);
  const titleW = hasVisual ? 7.35 : grid.contentWidth;

  slide.addText(data.title || '', {
    x: grid.marginX,
    y: 1.85,
    w: titleW,
    h: 3.9,
    fontFace: typography.fontFamily,
    fontSize: hasVisual ? 38 : 42,
    bold: true,
    color: colors.textPrimary,
    align: hasVisual ? 'left' : 'center',
    valign: 'middle',
    margin: 0,
  });

  if (p.visualPath) {
    addCard(slide, { x: 8.25, y: 1.65, w: 4.43, h: 4.35, fill: colors.canvas, borderColor: colors.borderSubtle }, tokens);
    addImageFit(slide, p.visualPath, { x: 8.42, y: 1.82, w: 4.09, h: 4.01 }, baseDir);
  } else if (p.imageSlot) {
    addImageSlot(slide, p.imageSlot, { x: 8.25, y: 1.65, w: 4.43, h: 4.35 }, tokens);
  }

  // Bottom metadata strip (PRÉSENTÉ PAR | ENCADRÉ PAR | MODULE | ANNÉE UNIVERSITAIRE)
  // v5.1: Auto-populates cleanly from meta.presenters[] / meta.supervisor / meta.module / meta.academicYear when props.metaItems is omitted
  let metaItems = Array.isArray(p.metaItems) ? [...p.metaItems] : [];
  if (metaItems.length === 0 && isAcademic) {
    const presenters = Array.isArray(ctx.meta?.presenters) && ctx.meta.presenters.length > 0
      ? ctx.meta.presenters
      : (ctx.meta?.author ? [ctx.meta.author] : []);
    if (presenters.length > 0) {
      metaItems.push({ label: 'PRÉSENTÉ PAR', value: presenters.join('\n') });
    }
    if (ctx.meta?.supervisor) {
      metaItems.push({ label: 'ENCADRÉ PAR', value: ctx.meta.supervisor });
    }
    if (ctx.meta?.module) {
      metaItems.push({ label: 'MODULE', value: ctx.meta.module });
    }
    if (ctx.meta?.academicYear) {
      metaItems.push({ label: 'ANNÉE UNIVERSITAIRE', value: ctx.meta.academicYear });
    }
  }

  slide.addShape('line', {
    x: grid.marginX,
    y: 6.32,
    w: grid.contentWidth,
    h: 0,
    line: { color: colors.borderSubtle, pt: 0.75 },
  });

  if (metaItems.length > 0) {
    const colW = grid.contentWidth / metaItems.length;
    metaItems.forEach((m, i) => {
      const mx = grid.marginX + i * colW;
      slide.addText(m.label || '', {
        x: mx,
        y: 6.44,
        w: colW - 0.15,
        h: 0.22,
        fontFace: typography.fontFamily,
        fontSize: 8.5,
        bold: true,
        color: colors.textCaption,
        margin: 0,
      });
      slide.addText(m.value || '', {
        x: mx,
        y: 6.68,
        w: colW - 0.15,
        h: 0.56,
        fontFace: typography.fontFamily,
        fontSize: 11,
        bold: true,
        color: colors.textPrimary,
        valign: 'top',
        margin: 0,
      });
    });
  }
}
