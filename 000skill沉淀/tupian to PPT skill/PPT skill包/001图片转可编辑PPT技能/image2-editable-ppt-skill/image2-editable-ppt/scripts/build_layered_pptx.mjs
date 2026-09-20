import fs from "node:fs/promises";
import path from "node:path";

function parseArgs(argv) {
  const out = {};
  for (let i = 0; i < argv.length; i += 1) {
    const token = argv[i];
    if (!token.startsWith("--")) continue;
    const key = token.slice(2);
    if (key === "help") out.help = true;
    else out[key] = argv[++i];
  }
  return out;
}

function usage() {
  return [
    "Usage:",
    "  node build_layered_pptx.mjs --spec deck.json --out deck.pptx [--qa-dir qa]",
    "",
    "Use scripts/run_build.py in normal workflows so Artifact Tool is initialized first.",
  ].join("\n");
}

async function writeBlob(filePath, blob) {
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

async function readImageBlob(filePath) {
  const bytes = await fs.readFile(filePath);
  return bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
}

function resolveAsset(specDir, assetPath) {
  if (!assetPath) return null;
  return path.isAbsolute(assetPath) ? assetPath : path.resolve(specDir, assetPath);
}

function contentTypeFor(filePath) {
  const ext = path.extname(filePath).toLowerCase();
  const known = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
  };
  if (!known[ext]) throw new Error(`Unsupported image extension: ${filePath}`);
  return known[ext];
}

function noLine() {
  return { style: "solid", fill: "none", width: 0 };
}

function lineConfig(el) {
  const width = Number(el.line_width ?? 0);
  if (!el.line || width <= 0) return noLine();
  return { style: "solid", fill: el.line, width };
}

function position(el) {
  return {
    left: Number(el.x),
    top: Number(el.y),
    width: Number(el.w),
    height: Number(el.h),
  };
}

function addText(slide, el) {
  const value = String(el.text ?? "");
  if (el.single_line && /[\r\n]/.test(value)) {
    throw new Error(`Element ${el.id}: single_line text contains a newline`);
  }
  const box = slide.shapes.add({
    geometry: "textbox",
    name: el.id,
    position: position(el),
    fill: "none",
    line: noLine(),
  });
  box.text = value;
  box.text.style = {
    typeface: el.font || "Arial",
    fontSize: Number(el.font_size ?? 16),
    bold: Boolean(el.bold),
    italic: Boolean(el.italic),
    color: el.color || "#111827",
    alignment: el.align || "left",
    verticalAlignment: el.valign || "top",
    wrap: el.single_line ? "none" : el.wrap || "square",
    autoFit: el.auto_fit || "shrinkText",
    insets: el.insets || { top: 0, right: 0, bottom: 0, left: 0 },
    lineSpacing: el.line_spacing,
  };
}

function addRect(slide, el) {
  const rounded = Number(el.radius ?? 0) > 0;
  slide.shapes.add({
    geometry: rounded ? "roundRect" : "rect",
    name: el.id,
    position: position(el),
    fill: el.fill || "none",
    line: lineConfig(el),
    borderRadius: rounded ? Number(el.radius) : undefined,
    shadow: el.shadow === true ? "shadow-sm" : el.shadow || undefined,
  });
}

function addEllipse(slide, el) {
  slide.shapes.add({
    geometry: "ellipse",
    name: el.id,
    position: position(el),
    fill: el.fill || "none",
    line: lineConfig(el),
    shadow: el.shadow === true ? "shadow-sm" : el.shadow || undefined,
  });
}

function addLine(slide, el) {
  const x1 = Number(el.x1);
  const y1 = Number(el.y1);
  const x2 = Number(el.x2);
  const y2 = Number(el.y2);
  const left = Math.min(x1, x2);
  const top = Math.min(y1, y2);
  const rawWidth = Math.abs(x2 - x1);
  const rawHeight = Math.abs(y2 - y1);
  const width = Math.max(rawWidth, 1);
  const height = Math.max(rawHeight, 1);
  const xOffset = rawWidth === 0 ? 0.5 : 0;
  const yOffset = rawHeight === 0 ? 0.5 : 0;
  slide.shapes.add({
    geometry: "custom",
    name: el.id,
    position: { left, top, width, height },
    fill: "none",
    line: lineConfig(el),
    customPaths: [
      {
        width,
        height,
        commands: [
          { moveTo: { x: x1 - left + xOffset, y: y1 - top + yOffset } },
          { lineTo: { x: x2 - left + xOffset, y: y2 - top + yOffset } },
        ],
      },
    ],
  });
}

function addPolygon(slide, el) {
  const points = (el.points || []).map(([x, y]) => [Number(x), Number(y)]);
  if (points.length < 3) throw new Error(`Element ${el.id}: polygon needs at least 3 points`);
  const xs = points.map(([x]) => x);
  const ys = points.map(([, y]) => y);
  const left = Math.min(...xs);
  const top = Math.min(...ys);
  const width = Math.max(Math.max(...xs) - left, 1);
  const height = Math.max(Math.max(...ys) - top, 1);
  const [first, ...rest] = points;
  slide.shapes.add({
    geometry: "custom",
    name: el.id,
    position: { left, top, width, height },
    fill: el.fill || "none",
    line: lineConfig(el),
    customPaths: [
      {
        width,
        height,
        commands: [
          { moveTo: { x: first[0] - left, y: first[1] - top } },
          ...rest.map(([x, y]) => ({ lineTo: { x: x - left, y: y - top } })),
          { close: {} },
        ],
      },
    ],
  });
}

async function addImage(slide, el, specDir) {
  const filePath = resolveAsset(specDir, el.path);
  await fs.access(filePath);
  slide.images.add({
    blob: await readImageBlob(filePath),
    contentType: contentTypeFor(filePath),
    alt: el.alt || `Image asset ${el.id}`,
    fit: el.fit === "cover" ? "cover" : "contain",
    position: position(el),
    name: el.id,
  });
}

async function addBackground(slide, background, width, height, specDir) {
  slide.background.fill = background?.fill || "#FFFFFF";
  if (!background?.path) return;
  const filePath = resolveAsset(specDir, background.path);
  await fs.access(filePath);
  slide.images.add({
    blob: await readImageBlob(filePath),
    contentType: contentTypeFor(filePath),
    alt: background.alt || "Clean no-text background plate",
    fit: background.fit === "contain" ? "contain" : "cover",
    position: { left: 0, top: 0, width, height },
    name: "layer-background-plate",
  });
}

function boundsFor(el) {
  if (el.type === "line") {
    return [Math.min(el.x1, el.x2), Math.min(el.y1, el.y2), Math.max(el.x1, el.x2), Math.max(el.y1, el.y2)];
  }
  if (el.type === "polygon") {
    const xs = el.points.map(([x]) => Number(x));
    const ys = el.points.map(([, y]) => Number(y));
    return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
  }
  return [Number(el.x), Number(el.y), Number(el.x) + Number(el.w), Number(el.y) + Number(el.h)];
}

function validateSlide(slideSpec, slideIndex, width, height) {
  const ids = new Set();
  const warnings = [];
  for (const el of slideSpec.elements || []) {
    if (!el.id) throw new Error(`Slide ${slideIndex + 1}: element without id`);
    if (ids.has(el.id)) throw new Error(`Slide ${slideIndex + 1}: duplicate element id ${el.id}`);
    ids.add(el.id);
    if (!el.type) throw new Error(`Slide ${slideIndex + 1}, ${el.id}: missing type`);
    if (!el.allow_out_of_bounds) {
      const [x0, y0, x1, y1] = boundsFor(el);
      if (x0 < 0 || y0 < 0 || x1 > width || y1 > height) {
        warnings.push(`${el.id} exceeds slide bounds [${x0}, ${y0}, ${x1}, ${y1}]`);
      }
    }
  }
  return warnings;
}

async function addElement(slide, el, specDir) {
  switch (el.type) {
    case "text":
      addText(slide, el);
      return;
    case "rect":
      addRect(slide, el);
      return;
    case "ellipse":
      addEllipse(slide, el);
      return;
    case "line":
      addLine(slide, el);
      return;
    case "polygon":
      addPolygon(slide, el);
      return;
    case "image":
      await addImage(slide, el, specDir);
      return;
    default:
      throw new Error(`Unsupported element type: ${el.type}`);
  }
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help || !args.spec || !args.out) {
    console.log(usage());
    process.exitCode = args.help ? 0 : 2;
    return;
  }

  const { Presentation, PresentationFile } = await import("@oai/artifact-tool");

  const specPath = path.resolve(args.spec);
  const outPath = path.resolve(args.out);
  const qaDir = args["qa-dir"] ? path.resolve(args["qa-dir"]) : null;
  const specDir = path.dirname(specPath);
  const spec = JSON.parse(await fs.readFile(specPath, "utf8"));
  const width = Number(spec.slide_size?.width ?? 1280);
  const height = Number(spec.slide_size?.height ?? 720);
  const slides = spec.slides || [];
  if (!slides.length) throw new Error("Deck spec has no slides");

  await fs.mkdir(path.dirname(outPath), { recursive: true });
  if (qaDir) await fs.mkdir(qaDir, { recursive: true });

  const layerOrder = { cleanup: 10, connector: 20, shape: 30, asset: 40, text: 50 };
  const warnings = [];
  const presentation = Presentation.create({ slideSize: { width, height } });

  for (const [index, slideSpec] of slides.entries()) {
    warnings.push(...validateSlide(slideSpec, index, width, height).map((message) => `slide ${index + 1}: ${message}`));
    const slide = presentation.slides.add();
    await addBackground(slide, slideSpec.background, width, height, specDir);
    const elements = [...(slideSpec.elements || [])].sort((a, b) => {
      const layerDelta = (layerOrder[a.layer] ?? 30) - (layerOrder[b.layer] ?? 30);
      if (layerDelta !== 0) return layerDelta;
      return Number(a.z ?? 0) - Number(b.z ?? 0);
    });
    for (const el of elements) await addElement(slide, el, specDir);

    if (qaDir) {
      const stem = `slide-${String(index + 1).padStart(2, "0")}`;
      await writeBlob(path.join(qaDir, `${stem}.png`), await presentation.export({ slide, format: "png", scale: 1 }));
      await fs.writeFile(path.join(qaDir, `${stem}.layout.json`), await (await slide.export({ format: "layout" })).text());
    }
  }

  if (qaDir) {
    await writeBlob(path.join(qaDir, "deck-montage.webp"), await presentation.export({ format: "webp", montage: true, scale: 1 }));
    await fs.writeFile(
      path.join(qaDir, "inspect.ndjson"),
      (await presentation.inspect({ kind: "slide,textbox,shape,image", maxChars: 250000 })).ndjson,
    );
    await fs.writeFile(
      path.join(qaDir, "build-report.json"),
      JSON.stringify({ spec: specPath, out: outPath, slide_count: slides.length, warnings }, null, 2),
    );
  }

  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(outPath);
  for (const warning of warnings) console.warn(`[WARN] ${warning}`);
  console.log(outPath);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
