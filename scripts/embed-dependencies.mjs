import { readFile, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "esbuild";

const projectRoot = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const htmlPath = resolve(projectRoot, "document-tools.html");
const libraries = [
  {
    name: "JSZip",
    packageName: "jszip",
    version: "3.10.1",
    source: "node_modules/jszip/dist/jszip.min.js"
  },
  {
    name: "jsPDF",
    packageName: "jspdf",
    version: "4.2.1",
    source: "node_modules/jspdf/dist/jspdf.umd.min.js"
  },
  {
    name: "pdf-lib",
    packageName: "pdf-lib",
    version: "1.17.1",
    source: "node_modules/pdf-lib/dist/pdf-lib.min.js"
  },
  {
    name: "marked",
    packageName: "marked",
    version: "16.4.1",
    source: "node_modules/marked/lib/marked.umd.js"
  },
  {
    name: "DOMPurify",
    packageName: "dompurify",
    version: "3.4.12",
    source: "node_modules/dompurify/dist/purify.min.js"
  }
];
const pdfJs = {
  name: "PDF.js",
  packageName: "pdfjs-dist",
  version: "6.1.200",
  mainSource: "node_modules/pdfjs-dist/build/pdf.mjs",
  workerSource: "node_modules/pdfjs-dist/build/pdf.worker.mjs"
};

function embeddedMarker(library) {
  return `data-embedded-library="${library.name}@${library.version}"`;
}

function prepareInlineSource(source) {
  return source
    .replace(/(?:\r?\n)?\/\/# sourceMappingURL=.*?(?=\r?\n|$)/g, "")
    .replace(/<\/script/gi, "<\\/script");
}

async function assertPackageVersion(packageName, expectedVersion) {
  const packagePath = resolve(projectRoot, "node_modules", packageName, "package.json");
  const packageMetadata = JSON.parse(await readFile(packagePath, "utf8"));
  if (packageMetadata.version !== expectedVersion) {
    throw new Error(
      `${packageName} version mismatch: expected ${expectedVersion}, found ${packageMetadata.version}.`
    );
  }
}

let html = await readFile(htmlPath, "utf8");
const vendorTags = [];

for (const library of libraries) {
  await assertPackageVersion(library.packageName, library.version);
  const librarySource = prepareInlineSource(
    await readFile(resolve(projectRoot, library.source), "utf8")
  );
  vendorTags.push([
    `<script ${embeddedMarker(library)}>`,
    `/* Embedded ${library.name} ${library.version}; see package-lock.json for provenance. */`,
    librarySource,
    "</script>"
  ].join("\n"));
}

await assertPackageVersion(pdfJs.packageName, pdfJs.version);
const pdfJsBuild = await build({
  entryPoints: [resolve(projectRoot, pdfJs.mainSource)],
  bundle: true,
  write: false,
  format: "iife",
  globalName: "pdfjsLib",
  platform: "browser",
  target: ["es2022"],
  minify: true,
  legalComments: "inline"
});
const pdfJsMainSource = prepareInlineSource(pdfJsBuild.outputFiles[0].text);
const pdfJsWorkerBuild = await build({
  entryPoints: [resolve(projectRoot, pdfJs.workerSource)],
  bundle: true,
  write: false,
  format: "iife",
  platform: "browser",
  target: ["es2022"],
  minify: true,
  legalComments: "inline"
});
const pdfJsWorkerBase64 = Buffer.from(
  prepareInlineSource(pdfJsWorkerBuild.outputFiles[0].text),
  "utf8"
).toString("base64");
const pdfJsMainMarker = `data-embedded-library="${pdfJs.name}@${pdfJs.version}"`;
const pdfJsWorkerMarker = `data-embedded-worker="${pdfJs.name}@${pdfJs.version}"`;
const pdfJsTags = [
  `<script ${pdfJsMainMarker}>`,
  `/* Embedded ${pdfJs.name} ${pdfJs.version}; see package-lock.json for provenance. */`,
  pdfJsMainSource,
  "</script>",
  `<template id="pdfjs-worker-base64" ${pdfJsWorkerMarker}>${pdfJsWorkerBase64}</template>`
].join("\n  ");
const appScriptMarker = "  <script>\n    (() => {";
const appScriptStart = html.lastIndexOf(appScriptMarker);
if (appScriptStart < 0) {
  throw new Error("Application script marker not found; unable to embed PDF.js.");
}
const embeddedVendorStart = html.indexOf(
  `  <script ${embeddedMarker(libraries[0])}>`
);
const localVendorStart = html.indexOf(
  `  <script src="${libraries[0].source}"></script>`
);
const vendorStart = embeddedVendorStart >= 0 ? embeddedVendorStart : localVendorStart;
if (vendorStart < 0 || vendorStart >= appScriptStart) {
  throw new Error("Vendor script boundary not found; refusing to rebuild the HTML.");
}

const dependencyRegion = [...vendorTags, pdfJsTags]
  .map((tag) => `  ${tag}`)
  .join("\n");
html = `${html.slice(0, vendorStart)}${dependencyRegion}\n${html.slice(appScriptStart)}`;

await writeFile(htmlPath, html, "utf8");
console.log(
  `Embedded ${libraries.length} fixed-version libraries and ${pdfJs.name} with its Worker in document-tools.html.`
);
