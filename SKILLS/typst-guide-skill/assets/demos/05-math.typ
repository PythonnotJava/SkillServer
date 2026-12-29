// Mathematical notation
// Compile with typst compile 05-math.typ

#set page(paper: "a5", margin: 1.4cm)
#set text(size: 11pt)
#set heading(numbering: "1.")

= Typesetting mathematics

== Inline and display math

The flow rate is $Q = rho A v + C$.

Spaces inside both delimiters create display math.

$ Q = rho A v + C $

== Scripts, fractions, and sums

$ 7.32 beta + sum_(i=0)^nabla (Q_i (a_i - epsilon)) / 2 $

== Vectors, matrices, and cases

$ v := vec(x_1, x_2, x_3) $

$ mat(1, 2, 3; 4, 5, 6; 7, 8, 9) $

$ f(x) = cases(
  0 & "if" x < 0,
  1 & "if" x >= 0,
) $

== Roots, binomial coefficients, and scalable delimiters

$ sqrt(a / b) + root(3, x) + binom(n, k) $

$ lr(⟨ (A + B) / 2 ⟩) $

== Multi-letter identifiers and alignment

$ Q = rho A v + "time offset" $

$ p(x) &= x^2 + 2x + 1 \
      &= (x + 1)^2 $

== Numbered equations

#set math.equation(numbering: "(1)")

$ integral_0^1 x^2 dif x = 1/3 $ <eq-int>

See @eq-int.
