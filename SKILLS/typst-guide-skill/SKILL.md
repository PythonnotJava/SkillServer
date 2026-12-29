---
name: typst-guide-skill
description: Write, debug, compile, and inspect Typst documents, templates, figures, bibliographies, and data-driven reports. Use for .typ files, Typst CLI workflows, and PDF, PNG, or SVG output.
---

# Typst authoring guide

Identify the entry file, project root, output format, and existing styles. Preserve the author's language, fonts, citation style, and page geometry. Check `typst --version` and `typst fonts` when behavior depends on the local installation. For CJK text, choose an installed font with the required glyphs.

## Build a document

Typst starts in markup mode. Use `#` to evaluate code, brackets to return content, and dollar signs for math. A string holds text. A content block can include formatting, references, and expressions.

```typst
#set page(paper: "a4", margin: 22mm)
#set text(size: 11pt)
#set heading(numbering: "1.1")
#set par(justify: true)
#let metric(label, value) = [*#label* #value]

= Results
#metric[Samples][24]
The mean is $mu = 1/n sum_(i=1)^n x_i$.
```

Use `set` for defaults and a narrowly scoped `show` rule for a custom appearance. Keep repeated layout in a template function and pass document content as the last argument. Label figures and equations and refer to them by label so numbering survives edits.

## Compile and check

Run these commands from this skill's directory. The bundled examples share the `assets` root, so `/data` resolves to [assets/data](assets/data).

```sh
typst compile --root assets assets/demos/09-data-loading.typ report.pdf
typst compile --root assets assets/demos/10-bibliography.typ citations.pdf
typst compile --root assets assets/demos/11-template/main.typ paper.pdf
typst compile --root assets --input draft=true assets/demos/13-cli-input.typ draft.pdf
```

For a user's project, point `--root` at the common ancestor of the entry file and its resources. Check the first compiler diagnostic, then recompile. Inspect the rendered pages for missing glyphs, clipping, unexpected page breaks, incorrect numbering, and unresolved citations. If compilation is unavailable, state what remains unverified.

## Choose a working example

| Task | Source |
| --- | --- |
| Basic document, markup, styles | [Hello](assets/demos/01-hello.typ), [markup](assets/demos/02-markup-basics.typ), [set and show](assets/demos/03-set-show-rules.typ) |
| Layout and math | [Page setup](assets/demos/04-page-setup.typ), [equations](assets/demos/05-math.typ) |
| Data and illustrations | [Tables](assets/demos/06-table.typ), [figures](assets/demos/07-figure-layout.typ), [CSV and JSON](assets/demos/09-data-loading.typ) |
| Reusable code | [Scripting](assets/demos/08-scripting.typ), [template](assets/demos/11-template/template.typ), [CLI inputs](assets/demos/13-cli-input.typ) |
| Papers | [Bibliography](assets/demos/10-bibliography.typ), [two-column paper](assets/demos/12-advanced-paper.typ) |

See [CLI recipes](assets/cli/common-commands.md) for watch, query, fonts, and image export. The optional [function schemas](tools.json) require a host that implements the bindings. The CLI works independently.
