// Pages, running headers, footers, and numbering
// Compile with typst compile 04-page-setup.typ

#set document(title: "Page Setup Demo", author: "Typst Guide")
#set text(size: 10.5pt)
#set par(justify: true)
#set heading(numbering: "1.")

#set page(
  paper: "a5",
  margin: (top: 2.2cm, bottom: 2cm, x: 1.5cm),
  header: context {
    if counter(page).get().first() > 1 {
      set text(8.5pt, fill: luma(40%))
      grid(
        columns: (1fr, 1fr),
        align(left)[Page Setup Demo],
        align(right)[Typst Guide Skill],
      )
      v(-0.3em)
      line(length: 100%, stroke: 0.4pt + luma(70%))
    }
  },
  footer: context {
    set text(9pt)
    align(center)[
      #counter(page).display("Page 1 of 1", both: true)
    ]
  },
)

// Give the first page a separate layout.
#align(center)[
  #v(1.5cm)
  #text(16pt, weight: "bold")[Page setup]
  #v(0.4em)
  #text(10pt)[Headers · Footers · Page numbers · Margins]
  #v(1cm)
]

#pagebreak()

= Paper size and margins

Use `#set page(paper: ..., margin: ...)` to set the paper size and margins. A dictionary can specify each side separately.

= Headers and footers

Use `context` to read the page counter in headers and footers. The header begins on this page.

= Columns

#columns(2, gutter: 12pt)[
  #lorem(40)
  #colbreak()
  #lorem(40)
]

= A single page override

#page(flipped: true, margin: 1cm)[
  = Landscape page
  Use `#page(...)[...]` for a single landscape page, such as a wide table.
  #lorem(20)
]
