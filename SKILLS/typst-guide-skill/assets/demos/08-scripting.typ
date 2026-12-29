// Variables, functions, conditions, and loops
// Compile with typst compile 08-scripting.typ

#set page(paper: "a5", margin: 1.3cm)
#set text(size: 10.5pt)
#set heading(numbering: "1.")

= Scripting

== Bindings and functions

#let site = "Alpha"
#let speed(year) = 100 + 3 * year
#let badge(body) = box(
  fill: luma(92%),
  inset: (x: 6pt, y: 3pt),
  radius: 3pt,
  body,
)

At site #badge[*#site*], the estimated speed in year 5 is *#speed(5)* m/year.

== Conditions

#let draft = true
#if draft [
  #text(fill: rgb("#a40"))[Draft watermark]
] else [
  Final version
]

== Loops

#let layers = ("Snow", "Firn", "Glacier ice")
#for (i, name) in layers.enumerate() [
  + Layer #str(i + 1) — #name
]

== Arrays and dictionaries

#let conf = (
  title: "Scripting Demo",
  n: 3,
  flags: (show_plot: true, bilingual: false),
)

Title — #conf.title. Repetitions — #conf.n.

#for k in range(1, conf.n + 1) [
  - item \##k
]

== Joining content

#let note(body) = [
  #set text(9pt, fill: luma(30%))
  #block(inset: 8pt, stroke: (left: 2pt + luma(60%)), body)
]

#note[
  Use `#` to enter code from markup. Inside code blocks, write expressions directly.
  Use `#let` to name complex logic and keep the prose readable.
]
