import { readFile, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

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

function embeddedMarker(library) {
  return `data-embedded-library="${library.name}@${library.version}"`;
}

function prepareInlineSource(source) {
  return source
    .replace(/(?:\r?\n)?\/\/# sourceMappingURL=.*?(?=\r?\n|$)/g, "")
    .replace(/<\/script/gi, "<\\/script");
}

let html = await readFile(htmlPath, "utf8");
const embeddedCount = libraries.filter((library) =>
  html.includes(embeddedMarker(library))
).length;

if (embeddedCount !== 0 && embeddedCount !== libraries.length) {
  throw new Error("Partial embedded-library state detected; refusing to overwrite the HTML.");
}

for (const library of libraries) {
  const packagePath = resolve(
    projectRoot,
    "node_modules",
    library.packageName,
    "package.json"
  );
  const packageMetadata = JSON.parse(await readFile(packagePath, "utf8"));
  if (packageMetadata.version !== library.version) {
    throw new Error(
      `${library.packageName} version mismatch: expected ${library.version}, found ${packageMetadata.version}.`
    );
  }

  const librarySource = prepareInlineSource(
    await readFile(resolve(projectRoot, library.source), "utf8")
  );
  const inlineTag = [
    `<script ${embeddedMarker(library)}>`,
    `/* Embedded ${library.name} ${library.version}; see package-lock.json for provenance. */`,
    librarySource,
    "</script>"
  ].join("\n");

  if (embeddedCount === libraries.length) {
    const escapedMarker = embeddedMarker(library).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const embeddedTagPattern = new RegExp(
      `<script ${escapedMarker}>[\\s\\S]*?<\\/script>`
    );
    if (!embeddedTagPattern.test(html)) {
      throw new Error(`Embedded script marker not found: ${embeddedMarker(library)}`);
    }
    html = html.replace(embeddedTagPattern, () => inlineTag);
  } else {
    const sourceTag = `<script src="${library.source}"></script>`;
    if (!html.includes(sourceTag)) {
      throw new Error(`Expected local script tag not found: ${sourceTag}`);
    }
    html = html.replace(sourceTag, () => inlineTag);
  }
}

// Keep adjacent vendor tags contiguous. This also removes any stale fragment
// left by an interrupted or older string-replacement build.
for (let index = 0; index < libraries.length - 1; index += 1) {
  const currentMarker = `<script ${embeddedMarker(libraries[index])}>`;
  const nextMarker = `<script ${embeddedMarker(libraries[index + 1])}>`;
  const currentStart = html.indexOf(currentMarker);
  const currentEnd = html.indexOf("</script>", currentStart) + "</script>".length;
  const nextStart = html.indexOf(nextMarker, currentEnd);
  if (currentStart < 0 || currentEnd < "</script>".length || nextStart < 0) {
    throw new Error("Unable to normalize adjacent embedded-library tags.");
  }
  html = `${html.slice(0, currentEnd)}\n  ${html.slice(nextStart)}`;
}

await writeFile(htmlPath, html, "utf8");
console.log(
  `${embeddedCount ? "Refreshed" : "Embedded"} ${libraries.length} fixed-version libraries in document-tools.html.`
);
