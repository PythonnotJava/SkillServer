// Tables and cell layout
// Compile with typst compile 06-table.typ

#set page(paper: "a5", margin: 1.3cm)
#set text(size: 10pt)
#set heading(numbering: "1.")

= Tables

== Basic table

#figure(
  table(
    columns: 3,
    align: (left, center, right),
    stroke: 0.5pt,
    inset: 6pt,
    table.header([Site], [Speed (m/y)], [Status]),
    [Alpha], [120], [Stable],
    [Beta], [85], [Retreating],
    [Gamma], [150], [Advancing],
  ),
  caption: [Measurements at three sites],
) <tab-basic>

See @tab-basic.

== Column widths and padding

#table(
  columns: (1fr, 2fr, 60pt),
  align: horizon,
  fill: (_, y) => if y == 0 { luma(90%) } else if calc.odd(y) { luma(97%) },
  stroke: (x, y) => if y == 0 { (bottom: 0.8pt) } else { (bottom: 0.3pt + luma(80%) ) },
  [ID], [Description], [Value],
  [1], [Mean annual thickness], [250 m],
  [2], [Terminus speed], [3.1 m/d],
  [3], [Mass balance], [-0.4 m w.e.],
)

== Merged cells

#table(
  columns: 3,
  stroke: 0.5pt,
  table.cell(colspan: 3, align: center, fill: luma(92%))[*Regional summary*],
  [North], [Center], [South],
  table.cell(rowspan: 2, align: horizon)[Data],
  [OK], [OK],
  [OK], [Fail],
)

== Numbering with figures

#set figure.caption(position: top)
#figure(
  table(
    columns: 2,
    [Parameter], [Value],
    [$rho$], [$917 "kg/m"^3$],
    [$g$], [$9.81 "m/s"^2$],
  ),
  caption: [Physical parameters],
)
