// Pass variables through --input.
// Compile with either command below.
//   typst compile 13-cli-input.typ
//   typst compile 13-cli-input.typ --input title="My Title" --input author="Ada" --input draft=true

#set page(paper: "a6", margin: 1.1cm)
#set text(size: 10.5pt)

#let title = sys.inputs.at("title", default: "CLI Input Demo")
#let author = sys.inputs.at("author", default: "Anonymous")
#let draft = sys.inputs.at("draft", default: "false") == "true"

#if draft [
  #set page(background: rotate(24deg, text(48pt, fill: rgb(255, 0, 0, 40))[DRAFT]))
]

#align(center)[
  #text(13pt, weight: "bold")[#title]
  #v(0.3em)
  #author
]

= Passing input

`sys.inputs` receives strings from `typst compile --input key=value`.

This build uses the following values.

- title: #title
- author: #author
- draft: #if draft [true] else [false]

Use these options to configure CI builds, cover details, and draft watermarks.
