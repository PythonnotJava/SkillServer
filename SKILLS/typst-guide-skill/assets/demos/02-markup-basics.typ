// Headings, lists, emphasis, links, and code
// Compile with typst compile 02-markup-basics.typ

#set page(paper: "a5", margin: 1.5cm)
#set par(justify: true)
#set heading(numbering: "1.")

= Markup basics

== Emphasis and code

A paragraph with *bold*, _italic_, *_bold italic_*, #underline[underlined], and #strike[deleted] text.

Inline code looks like `let x = 1`.

A code block keeps its indentation.

```python
def flow(q, a):
    return q / a
```

== Lists

An unordered list groups related topics.

- Climate
  - Temperature
  - Precipitation
- Topography
- Geology

An ordered list shows a sequence.

+ Collect data
+ Build a model
+ Validate the results

A term list pairs concepts with definitions.

/ Typst: A programmable typesetting system
/ Markup: The default mode for document text
/ Set rule: A rule that configures element defaults

== Links and footnotes

Visit the #link("https://typst.app")[Typst website].#footnote[This is a sample footnote.]

See @sec-review for a review.

== Block quotes

#quote(block: true, attribution: [Typst Docs])[
  Typst combines powerful automation and high-quality typography with speed and ease of use.
]

== Review <sec-review>

This section covers common markup for everyday writing.
