// Citations and bibliography
// Compile from the skill directory.
//   typst compile --root assets assets/demos/10-bibliography.typ
// Alternatively, run the next command from the assets directory.
//   typst compile --root . demos/10-bibliography.typ

#set page(paper: "a5", margin: 1.4cm)
#set text(size: 10.5pt)
#set par(justify: true)
#set heading(numbering: "1.")

= Methods

We follow the framework for glacier melt described in @glacier-melt and the continuum treatment in @fluid-basics.

For details of the numerical experiments, see @ice-sheet-model.

= Discussion

Repeated citations refer to the same entry @glacier-melt.

= References

#bibliography("/data/works.bib", title: none, style: "ieee")
