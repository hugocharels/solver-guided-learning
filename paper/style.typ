// Page style and helpers of the article. Imported by main.typ (and, for three helpers, by brief/brief.typ).

#let Ts = $T^*$

// A place where text or a result will go.
#let todo = text(fill: rgb("#777"), style: "italic")[To be completed.]
// A sentence or a number that can only be written later.
#let later(body) = text(fill: rgb("#777"), style: "italic", body)
// A reference that is not in refs.bib yet: add an entry only after checking it online.
#let missing(what) = text(fill: rgb("#b03030"), size: 0.9em)[[reference to add: #what]]

// The first words of the caption of a figure drawn from invented values (scripts/example_figures.py), in red.
#let invented = text(fill: rgb("#c00000"), weight: "bold")[Example drawn with invented values: we do not have these data yet.]

// A research question: #rq("RQ1")[Which interventions ...?]
#let rq(label, body) = block(width: 100%, inset: (left: 1.6em, right: 1.6em), above: 0.7em, below: 0.7em, [*#label.* #emph(body)])

// A numbered definition: #defn("Dead end")[A state in which ...]
#let defn-counter = counter("definition")
#let defn(name, body) = block(width: 100%, above: 0.9em, below: 0.9em)[#defn-counter.step()*Definition #context defn-counter.display() (#name).* #body]

// The last line of a table: table(..., bottomrule)
#let bottomrule = table.hline(stroke: 0.8pt)

// Journal layout: single column, black headings, tables with three rules, captions with a bold label.
#let article(title: "", body) = {
  set document(title: title)
  set page(paper: "a4", margin: (x: 3.25cm, top: 2.8cm, bottom: 3cm), numbering: "1")
  set text(font: "New Computer Modern", size: 10pt, lang: "en")
  set par(justify: true, leading: 0.6em, spacing: 0.95em)
  set heading(numbering: "1.1")
  show heading.where(level: 1): it => block(above: 1.9em, below: 0.9em, sticky: true, text(size: 12pt, it))
  show heading.where(level: 2): it => block(above: 1.3em, below: 0.7em, sticky: true, text(size: 10.5pt, it))
  show heading.where(level: 3): it => block(above: 1.3em, below: 0.65em, sticky: true, text(size: 10pt, weight: "bold", it))
  show table.cell.where(y: 0): strong
  set table(stroke: (x, y) => (top: if y == 0 { 0.8pt } else if y == 1 { 0.5pt } else { 0pt }, bottom: 0pt), inset: (x: 5pt, y: 3.2pt))
  show table: set text(size: 8.6pt)
  show table: set par(justify: false, leading: 0.5em)
  show figure.caption: set text(size: 8.8pt)
  show figure.caption: set par(justify: true)
  show figure.caption: it => block(width: 100%, align(left)[*#it.supplement #context it.counter.display(it.numbering).* #it.body])
  show figure: set block(breakable: false, above: 1.3em, below: 1.3em)
  show figure.where(kind: table): set figure.caption(position: top)
  set list(indent: 0.6em)
  set enum(indent: 0.6em)
  set math.equation(numbering: "(1)")
  // Typst's APA style prints "(2019, )" for a conference paper without volume or pages and for a preprint: it writes the
  // comma of a month the entry does not have. shortcut: the comma is removed here; drop this rule once Typst prints "(2019)".
  show bibliography: it => {
    show ", )": ")"
    it
  }
  body
}
