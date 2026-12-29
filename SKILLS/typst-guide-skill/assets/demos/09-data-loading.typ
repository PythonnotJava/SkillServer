// Load CSV and JSON data.
// Compile from the skill directory with assets as the project root.
//   typst compile --root assets assets/demos/09-data-loading.typ
// Alternatively, from the assets directory use the following command.
//   typst compile --root . demos/09-data-loading.typ

#set page(paper: "a5", margin: 1.3cm)
#set text(size: 10.5pt)
#set heading(numbering: "1.")

= Loading data

== JSON

#let meta = json("/data/sample.json")

- Title — *#meta.title*
- Author — #meta.author
- Version — #meta.version
- Sites — #str(meta.metrics.sites)
- Tags — #meta.tags.join(", ")

== CSV

#let rows = csv("/data/sample.csv")
// The first row contains column names.
#let header = rows.first()
#let body = rows.slice(1)

#figure(
  table(
    columns: header.len(),
    align: left,
    stroke: 0.4pt,
    inset: 5pt,
    table.header(..header),
    ..body.flatten(),
  ),
  caption: [Observations imported from CSV],
)

== Other formats

Typst also supports `yaml`, `toml`, `xml`, `read`, and `cbor`.
A leading `/` resolves from the project root set by `--root`.
