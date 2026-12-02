// Generate the Sphinx-compatible HTML for the PLC guide's Structured Text example.
const { readFileSync } = require("node:fs");
const hljs = require("highlight.js/lib/core");

hljs.registerLanguage("iecst", require("highlightjs-structured-text"));

const tokens = {
  built_in: "kt",
  comment: "c",
  keyword: "k",
  literal: "kc",
  number: "m",
  operator: "o",
  string: "s",
  tag: "k",
  title: "kd",
};
const source = readFileSync(process.argv[2], "utf8");
const html = hljs.highlight(source, { language: "iecst" }).value
  .replace(/class="hljs-([\w-]+)"/g, (_, scope) => {
    if (!(scope in tokens)) throw new Error(`Unmapped IEC Structured Text token: ${scope}`);
    return `class="${tokens[scope]}"`;
  })
  // Close and reopen token spans at line breaks so they stay inside Sphinx's line wrappers.
  .replace(/<span class="([a-z]+)">([^<]*\n[^<]*)<\/span>/g, (_, css, text) =>
    text.split("\n").map(line => line && `<span class="${css}">${line}</span>`).join("\n"),
  );
const lines = html.match(/[^\n]*\n|[^\n]+$/g).map(
  (line, i) => `<span data-line="${i + 1}">${line}</span>`,
);

process.stdout.write(
  '<!-- Generated from tray-indicator.st. See README.md to regenerate. -->\n'
  + '<div class="highlight-st notranslate"><div class="highlight"><pre><span></span>'
  + lines.join("") + '</pre></div></div>\n',
);
