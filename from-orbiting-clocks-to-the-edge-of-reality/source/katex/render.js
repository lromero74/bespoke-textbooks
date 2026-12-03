#!/usr/bin/env node
// Pre-render the book's TeX blocks to static KaTeX HTML.
//
// Usage: node render.js <blocks.json> <out.json> <cache.json>
//   blocks.json: [{id, tex, display}, ...]
//   out.json:    {id: rendered_html, ...} (written on success)
//   cache.json:  {sha: rendered_html, ...} (read and updated; keyed by
//                sha256(tex + display + katex version))
//
// Exit nonzero (with the KaTeX error on stderr) if any block fails to
// render, so build.py fails loudly instead of shipping broken math.
"use strict";
const crypto = require("crypto");
const fs = require("fs");
const katex = require("katex");

const KATEX_VERSION = require("katex/package.json").version;

// \cancel{...} with NESTED braces (\cancel{\mathrm{m}}): match balanced
// braces by hand. Maps to a plain span so the strike is CSS
// (text-decoration), which survives print renderers that cannot draw
// KaTeX's native SVG diagonal strike.
function withCancelSpans(tex) {
  let out = "", i = 0;
  while (true) {
    const k = tex.indexOf("\\cancel{", i);
    if (k < 0) {
      out += tex.slice(i);
      break;
    }
    out += tex.slice(i, k);
    let d = 0, j = k + "\\cancel".length;
    const start = j;
    for (; j < tex.length; j++) {
      if (tex[j] === "{") d++;
      else if (tex[j] === "}") {
        d--;
        if (d === 0) break;
      }
    }
    if (d !== 0) {
      throw new Error("unbalanced \\\\cancel braces in: " + tex.slice(k, k + 60));
    }
    const inner = tex.slice(start + 1, j);
    out += "\\htmlClass{kcancel}{" + inner + "}";
    i = j + 1;
  }
  return out;
}

function keyOf(tex, display) {
  return crypto.createHash("sha256")
    .update(tex + "\x00" + (display ? "1" : "0") + "\x00" + KATEX_VERSION, "utf8")
    .digest("hex");
}

function main() {
  const [blocksPath, outPath, cachePath] = process.argv.slice(2);
  if (!blocksPath || !outPath || !cachePath) {
    console.error("usage: node render.js <blocks.json> <out.json> <cache.json>");
    process.exit(2);
  }
  const items = JSON.parse(fs.readFileSync(blocksPath, "utf8"));
  let cache = {};
  try {
    cache = JSON.parse(fs.readFileSync(cachePath, "utf8"));
  } catch (e) {
    if (e.code !== "ENOENT") throw e;
  }
  const out = {};
  let hits = 0;
  for (const it of items) {
    const key = keyOf(it.tex, it.display);
    if (Object.prototype.hasOwnProperty.call(cache, key)) {
      out[it.id] = cache[key];
      hits++;
      continue;
    }
    let html;
    try {
      html = katex.renderToString(withCancelSpans(it.tex), {
        displayMode: !!it.display,
        throwOnError: true,
        strict: "warn",
        trust: true,
      });
    } catch (e) {
      console.error(`katex render failed for block ${JSON.stringify(it.id)}: ${e.message}`);
      process.exit(1);
    }
    cache[key] = html;
    out[it.id] = html;
  }
  fs.writeFileSync(cachePath, JSON.stringify(cache, null, 1) + "\n");
  fs.writeFileSync(outPath, JSON.stringify(out));
  console.log(`rendered ${Object.keys(out).length} blocks (${hits} cache hits, katex ${KATEX_VERSION})`);
}

main();
