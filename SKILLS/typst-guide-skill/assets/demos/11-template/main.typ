// Importing the document template
// Compile with typst compile main.typ
// Run the command in the 11-template directory.

#import "template.typ": conf

#show: conf.with(
  title: "Making a Template",
  authors: ("Ada Lovelace", "Typst Guide"),
  abstract: [
    The template combines page styles and title layout in a function.
    Apply it using `#show: conf.with(...)`.
  ],
)

= Introduction

The template handles recurring layout choices so the entry file can focus on the argument.

= Design

+ Accept named arguments and `body` in `#let conf(...) = { ... }`.
+ Keep `set` rules inside the function.
+ Apply the template with `#show: conf.with(...)`.

= Conclusion

A shared template keeps a team's documents consistent.
