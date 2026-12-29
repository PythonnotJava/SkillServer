// Set and show rules
// Compile with typst compile 03-set-show-rules.typ

#set page(paper: "a5", margin: 1.4cm)
#set text(size: 10.5pt)
#set par(justify: true, leading: 0.65em)
#set heading(numbering: "1.1")
#set list(indent: 1em, marker: ([•], [--]))
#set enum(indent: 1em)

// Customize the appearance of top-level headings.
#show heading.where(level: 1): it => {
  set text(weight: "bold", size: 14pt)
  block(above: 1.1em, below: 0.7em)[
    #smallcaps[Section]
    #h(0.4em)
    #counter(heading).display()
    #h(0.4em)
    #it.body
  ]
}

#show link: underline
#show raw.where(block: true): it => block(
  width: 100%,
  fill: luma(95%),
  inset: 8pt,
  radius: 3pt,
  it,
)

= Set and show rules

A set rule changes the defaults for *subsequent* elements. A show rule controls how they appear.

== Paragraphs and text

This paragraph uses justified text. The rules at the top of the file control type size and line spacing.

== List styles

- first
- second
  - nested

+ one
+ two

== Link styles

#link("https://typst.app/docs")[The show rule underlines this documentation link].

== Code block styles

```typ
#set text(size: 12pt)
#show heading: strong
```
