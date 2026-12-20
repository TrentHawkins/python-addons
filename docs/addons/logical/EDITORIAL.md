# Paper decisions and review notes

Working record, updated 2026-12-20. The manuscript is `main.lyx`; the bibliography
is `main.bib`. This record distinguishes the author's decisions from proposals.

## Markdown export, 2026-12-20

- Keep LyX as the authoring format and generate a Markdown representation from
  its native structure. Do not reproduce page layout, box decorations, fonts,
  or physical source line wrapping in Markdown.
- Render headings, links, emphasis, lists, and tables with ordinary Markdown
  conventions. Use `1.` for every numbered item, bullets for other lists, bold
  description labels, italic labeling-list labels, and ordinary paragraphs for
  boxes. Preserve nested-list structure. Resolve heading references to hash
  links and other references to readable text; retain footnotes.
- Inline code uses backticks; display listings use language-tagged fences.
  Resolve child documents and external source excerpts relative to the LyX file
  that includes them, preserving source indentation and range selectors.
- Use dollar-delimited TeX math, with blank lines around display equations.
  The exporter expands LyX `FormulaMacro` declarations (zero or required
  braced arguments). Package-specific notation uses an explicit math-only
  compatibility rule table: double-struck one is `\text{𝟙}` rather than a
  possibly ordinary-looking `\mathbb{1}`, and the custom relation squares are
  expressed through standard square and negation commands. These translations
  apply only to the generated Markdown, never to the manuscript or Python code.
- The documentation-only utility is `docs/lyx2md.py`. From the repository root:

  ```sh
  python docs/lyx2md.py docs/addons/logical/main.lyx --strict -o docs/addons/logical/main.md
  ```

  Without `-o`, it writes to standard output. `--strict` rejects unsupported
  structures reported as warnings. It does not execute TeX or Python listings,
  interpret arbitrary LaTeX preambles, or promise a full LyX/TeX implementation.
  Extend its explicit rules when a new semantic construct is introduced.

## Definition boxes, 2026-12-19

- Present definitions in native LyX shaded boxes using the existing `codebox`
  framing style, without theorem numbering or labels. Preserve consecutive
  definition paragraphs and their nested lists within the same box.
- Use 7.5 pt top and bottom padding for shaded boxes and 5 pt for display
  listings (including file excerpts). Keep the shared frame style and override
  the two dimensions locally for the shaded environment.
- Apply this convention to Foundations only for now; Algebra will be rewritten
  separately. Retain the theorem modules while other environments use them.

## Foundations conventions, 2026-12-18

- Assume the axiom of choice throughout. Retain the surjection characterization
  of cardinality comparison with the empty-codomain exception.
- An indexed family is determined by its indices and assigned values,
  independently of an ambient codomain. Identify the function set `F^E` with
  the indexed product by a canonical bijection, retaining `A^0 = {()}` for
  tuples independently of their carrier.
- Describe an injection's inverse as an inverse on its image; retain the
  canonical surjection when writing the composition with that inverse.

## Foundations bridges, 2026-12-20

- Distinguish runtime-checkable classes from type annotations and nominal
  subclassing from arbitrary inclusion of instance sets. Fix the class
  argument of `isinstance` to obtain a unary indicator function; the displayed
  signature is restricted to classes.
- Close Foundations with set exponentiation expressed at the signature level
  by `typing.Callable[[E], F]` and the indicator representation of the power
  set by `typing.Callable[[E], bool]`. These annotations do not enforce
  totality or independence from state.

## Set membership notation, 2026-12-14

- Use `\in` and `\notin` for membership and nonmembership throughout, including
  quantified ranges and indices. This supersedes the earlier membership colon;
  keep the colon in function signatures.
- Leave the existing `\mid` separators unchanged in this pass.

## Relation-law table, 2026-12-07

- Separate the law and condition reference table from the relation-type matrix.
  Keep the same property names and order in both. In the matrix, a filled bullet
  marks a chosen defining axiom, an open circle marks a consequence of those
  axioms, and a blank means the law is not guaranteed.
- Use prose-only captions. Put the legend beneath the matrix only, where the
  function columns are described as maps with the same set as domain and
  codomain.

## Single-operation Python bridges, 2026-12-04

- Use `typing.Self` for homogeneous operands and results. The semigroup
  illustration adds only associativity; equivalence is a separate design
  axis. Keep the mathematical treatment of congruences.
- Treat these inline classes as implementation sketches, not library interfaces.
  Show the monoid identity as a class method and the right-identity shortcut;
  assume the analogous reflected shortcut and delegate other cases to the
  inherited operation. Leave constructor coercion out of the bridge.
- Use an instance method for inversion, and derive right division by calling
  it on the right operand.

## Logical connectives in formulas, 2026-12-02

- Use prose or `\text{ and }` when joining statements for readability. Keep
  logical symbols where their role in a formal predicate or deduction matters.

## Tuple indexing and ellipses, 2026-12-02

- Use `\mathbb{N}_{n}^{*} = \{1,\ldots,n\}` for the index set of an `n`-tuple,
  including `\mathbb{N}_{0}^{*} = \varnothing`. This supersedes the zero-based
  finite tuple convention. Use `\mathbb{Z}_{n} = \mathbb{Z}/n\mathbb{Z}` for
  the integers modulo `n`, with `n > 0`.
- Write mathematical ellipses as `\ldots` and keep `...` in Python listings.
- In Algebra, write finite tuples as `(a_1,\ldots,a_n)` and use explicit
  lower and upper bounds for finite repeated operations. Index the infinite
  unions by `n:\mathbb{N}`.

## Groups and rings, 2026-12-02

- Allow the empty magma and semigroup. Require a subgroup to be nonempty
  in both closure criteria. Use `\odot` for the abstract binary operation,
  `\oslash` for its right division in a group, `/` for division in rings, and
  `\circ` for function composition. Use injective and surjective homomorphism
  in prose, and define an endomorphism using the same algebraic structure as
  source and target.
- State the left and right cancellation laws for semigroups and derive them
  for groups using inversion. Use additive cancellation in the proof that
  zero is absorbing in a ring.
- Use rings with multiplicative identity, subrings sharing that identity, and
  ring homomorphisms preserving it. Define a division ring via the group of
  nonzero elements, with `0 \ne 1`, and a field via commutativity. Right division
  in a division ring allows every numerator and requires a nonzero denominator.
- Write the repeated monoid operation as `\bigodot\nolimits` in increasing
  index order, with the identity as its nullary case. Use `\sum\nolimits` and
  `\prod\nolimits` for its additive and multiplicative specializations,
  with indices ranging from `1` to `n`.
- Define monoid exponentiation on `\mathbb{N}\times M` by repeating one
  element. Write `a^{\odot n}` to specify the operation and `a^n` when the
  operation is understood. Extend exponentiation to integer exponents in a
  group by taking the corresponding positive power of the inverse.
- In a ring, write `ka` for exponentiation in the additive group and `a^n`
  for exponentiation in the multiplicative monoid. The former gives integer
  scalar multiplication, with `ka = (k1)a`. Integer multiplicative powers
  are defined on the group of invertible elements.

## Unary and nullary Python bridges

- Show a plain instance method for the unary operator and a class method for
  the nullary operator. Describe the property and stored class attribute
  alternatives in prose after their respective listings.

## Composition and inverses, 2026-12-01

- Define composition, identity maps, and inverses under Functions. Distinguish
  the inverse on the image of an injection from the inverse on the full codomain
  of a bijection. Algebra addresses preservation of the operation.
- Leave the remaining Python bridges and the development of `Dist` for later.

## Closure under fixed-arity and variadic operators, 2026-11-28

- Keep the author's compact Algebra opening without the operator and closure
  examples. Test closure on each operator's domain intersected with the finite
  tuples over the subset, so the same definition covers both kinds of operator.
- The closure is the intersection of the closed supersets within the carrier.

## Algebra opening reconstructed after the crash, 2026-11-28

- At the author's request, reconstruct the lost opening from prose fragments
  recovered from the 12:53 LyX crash dump. This is not an exact restoration:
  embedded mathematics and final paragraph order were only partly recoverable.
- Restore n-ary operators, nullary/unary/binary cases, variadic operators, and
  closure expressed through operator arities. Preserve the surviving closure
  examples and everything from “Sets with a single operation” onward.
- Reconstructed choices: `arity f = n` (the cached formula was inconsistent),
  a nullary operator selecting zero as an example rather than the only such
  operator, and sum rather than the alternative recovered mean example.
  The closure formula uses a fixed family of finite-arity operators; these
  supplied formulas are editable reconstructions, not recovered verbatim text.
- Original copies, recovered prose, and provenance remain in the local,
  Git-ignored `.cache/lyx-recovery-2026-11-28/` directory.

## Algebra notation alignment, 2026-11-28

- Apply the Foundations conventions to Algebra: `:` denotes membership and
  function signatures; `\mid` separates quantifiers from their statements,
  set-builder conditions, and mapping signatures from their rules.
- This is a notation pass in preparation for the author's rewrite, not a
  revision or endorsement of the existing algebraic claims. Preserve the
  section structure, operation symbols, and listing/preamble settings.

## Empty products and tuples, 2026-11-27

- Separate general indexed products, finite Cartesian powers, and tuple
  concatenation. The tuple indexing convention above now applies to `A^n`.
- The empty product `A^0 = {()}` contains the unique empty indexed family,
  independently of `A`, including the empty set. Do not confuse the empty tuple
  with the singleton containing it.
- State finite tuple concatenation as the canonical bijection
  `A^m × A^n → A^(m+n)`, with the empty tuple neutral. Avoid ordinary union of
  arbitrary index sets, which can identify distinct positions.
- In Python, distinguish the value `()` from its annotation `tuple[()]`;
  `tuple[A, ...]` allows arbitrary finite length rather than a fixed power.

## Foundations corrections, 2026-11-21

- Keep the author's restored introductory Python bridges, superseding their
  retirement below. View classes through their instances without claiming that
  every set is represented by a class.
- Distinguish singleton `None`/`NoneType` from the empty static type `typing.Never`;
  nominal inheritance from general set inclusion; and a common subclass from the
  whole intersection. Keep function signatures illustrative and distinguish
  iterable traversal and finite tuples from arbitrary indexed functions.
- Make ambient sets explicit where needed, use a bijection rather than literal
  equality between subsets and indicator functions, and qualify the
  infinite/proper-subset characterization by the axiom of choice.
- Preserve the single cross-product fraction equivalence on nonzero pairs and
  the separate constructor-input convention. Leave comparison classes, library
  code, Algebra, bibliography, and listing styles unchanged in this pass.

## Presentation decisions, 2026-11-17

- Retire the introductory sets-as-types analogy, superseding the earlier loose
  correspondence convention. Remove membership/`isinstance`, containment/
  `issubclass`, union-type, and family/product-to-`tuple` explanations.
- Remove the syntax-only class, function, and method declaration examples,
  including the generic relation stub. The paper is not an introduction to Python
  syntax or its type system.
- Preserve the mathematical development: sets, functions, families, indicator
  functions, relations, quotients, and orders remain independently meaningful.
- Retain Python where the implementation contributes a mathematical design
  choice: quotient equality through `__eq__`, comparison contracts, cyclic
  defaults, and the subsequent concrete numeric development.
- Call these retained mathematics-to-implementation passages bridges. Keep the
  distinction between representatives and quotient values explicit. A total order
  strengthens the laws of the comparison interface without adding operations;
  describe its negated strict comparisons as a specialization, not a guaranteed
  performance optimization.
- The author has included source excerpts for `Equivalence`, `Partial`, and
  `Total`; keep their file references repository-relative.
- Keep a single fraction-equivalence relation: equality of cross products.
  Its extended non-negative domain consists of natural-number pairs other than
  `(0, 0)`. Remove the auxiliary normalization map and second equivalence relation;
  do not identify `(0, 0)` with any value through cross-product equality.
- The proposed `(0, 0)` to `(1, 1)` resolution is solely a constructor-input
  convention, applied before a value is formed. Accepting such input does not make
  it a representative in the quotient or modify the equivalence relation.
- Fraction equivalence alone does not determine arithmetic on indeterminate
  inputs. In particular, assigning `0 * infinity = 1` does not preserve ordinary
  multiplication's associativity. Library alignment is a separate implementation
  task; this paper edit does not change constructors or arithmetic methods.
- Use inline code for identifiers in prose and proper display listings for
  implementations. Mathematical equivalences remain mathematical displays;
  do not create a separate category of quoted inline-listing pseudo-equations.
- Preserve the existing listing styles and preamble. This cleanup changes the
  manuscript and this record, not the library implementation or Algebra.

## Current scope decisions, 2026-11-16

- Retire the standalone `listings/` directory. Existing source excerpts come
  directly from the library and use repository-relative paths.
- Introduce further source excerpts progressively; do not include the remaining
  material merely to complete an inventory.
- Revise the agreed comparison defaults and their adjacent explanations.
  Further listing inclusions and discussion of Algebra remain deferred.
- Remove `Extensible`, its custom `key` property, and the code illustration tied
  to the axiom of extensionality. Retain the mathematical axiom itself.
- `Equivalence` retains the `==` / `!=` cycle; either comparison suffices.
  `__eq__` interprets equality of quotient values while Python instances remain
  representatives. No normalization, canonical representative, or hashability is
  required. Other relations on quotient values must respect the same equivalence.
- Use a single `Partial` interface for orders evaluated through representatives;
  remove the separate `Pre` class. The underlying partial order is on equivalence
  classes. A reflexive, transitive representative relation must have mutual
  comparison equivalent to the chosen equivalence, so the quotient order is
  well-defined and antisymmetric. Arbitrary unrelated equivalence does not suffice.
- `Partial` retains the small converse cycle between `<=` and `>=`; either weak
  comparison suffices. Its default `==` is mutual weak comparison, and strict
  comparisons exclude equivalent values. Ordinary partial orders are the case
  where the equivalence is value equality.
- `Total` retains that small cycle and adds negated weak comparisons as the strict
  comparisons. Either `<=` or `>=` suffices; a strict comparison alone does not.
  Totality is a law on the represented equivalence classes, not on object identity.
- Do not validate sufficient comparison overrides yet: an ungrounded cycle may
  raise `RecursionError`.

Earlier review findings below are historical notes; check the current source
before treating an item as still outstanding.

## Agreed direction

- Address a mathematically knowledgeable reader with concise, concentrated prose.
- Prefer notation where it expresses a notion more precisely and economically;
  introduce the notation needed by later arguments.
- Develop the mathematics independently of the current library implementation.
  Programming problems may motivate definitions without determining their form.
- The current comparison illustrations use default-bearing abstract base
  classes, not a duplicated protocol layer. Keep standard typing names qualified
  by `typing` when they are used.
- The repository will accompany the paper and be referenced from it.
- Seek one principal textbook as a consistent reference for foundational
  terminology, definitions, and presentation.
- Select that reference for the classical foundational material itself, not
  for the library's eventual direction. Prefer a concrete classical development
  over a specialist universal-algebra framework for this purpose.

## Open decisions

- Where further code belongs: beside its mathematical context, at section ends,
  or in an appendix.
  The old standalone listings have been retired; new inclusions are deferred.
- Which principal reference to adopt. The shortlist below is not yet an
  author-approved bibliographic choice; `main.bib` remains empty.

## Current reference brief: classical foundations first

The author's refined scope supersedes the earlier universal-algebra-oriented
ranking below. The draft showcases the desired level and connections; it is
not a reason to anticipate later library-specific mathematics.

Desired progression: sets; relations; maps as suitably constrained relations;
subsets represented by characteristic maps and the corresponding representation
of relations; equivalence relations, partitions, and quotients; orders; then
classical algebraic structures through fields and vector spaces. Lattices and
related topics may follow, but should not organize the initial development.

### Hungerford — current leading Springer candidate

Thomas W. Hungerford, *Algebra*, Graduate Texts in Mathematics 73,
[Springer](https://link.springer.com/book/10.1007/978-1-4612-6101-8).

The introduction covers sets/classes, functions, relations/partitions,
products, and order. The main text develops groups, rings, modules, fields,
and linear algebra. This makes it a strong classical reference candidate,
without requiring universal algebra as the organizing subject.

**Caveats:** it is a graduate-level reference, not a brief elementary textbook;
the introductory material is compressed. The exact treatment of every desired
bridge, especially characteristic maps, remains to be checked in the text.
The [publisher's front matter and contents](https://link.springer.com/content/pdf/bfm:978-1-4612-6101-8/1)
establish the overall coverage, not that every connection is developed in the
author's preferred form or sequence.

### Mac Lane and Birkhoff — broader classical alternative

Saunders Mac Lane and Garrett Birkhoff, *Algebra*, third edition (1988;
AMS Chelsea Publishing). This is distinct from their *A Survey of Modern Algebra*.

The opening includes sets, functions, relations, binary operations, equivalence
relations, quotient sets, semigroups, and monoids. Subsequent chapters treat
groups, rings, modules, vector spaces, and fields. See the
[authors' preface and contents reproduced by MacTutor](https://mathshistory.st-andrews.ac.uk/Extras/Birkhoff_books/).

**Caveat:** Chapter IV introduces universal constructions, categories, posets,
and lattices before vector spaces, despite a later dedicated lattice chapter.
It is therefore a coverage candidate, not an exact match to the requested order
or avoidance of additional abstraction. The precise characteristic-map treatment
also remains unverified.

These are recommendations for inspection, not adopted bibliography entries.
The next comparison should test the classical preliminaries and basic
structures, including the requested relation/function/indicator connections,
rather than prioritize closure, lattice theory, or the eventual library design.

## Earlier annotated shortlist (background references)

These are candidates, not adopted references. Coverage was checked against
publisher contents and available introductory material; the fit assessments
below are editorial recommendations, not a full stylistic comparison of the
books. They reflect the earlier, broader brief and no longer set the priority
for the principal reference. Distinguish a mathematical authority from a model
for presentation.

### Burris and Sankappanavar — the original recommendation

Stanley N. Burris and H. P. Sankappanavar, *A Course in Universal Algebra*,
Springer, Graduate Texts in Mathematics 78 (1981).

- [Publisher record](https://link.springer.com/book/9781461381327).
- [Author-hosted corrected 2012 edition](https://math.uwaterloo.ca/~snburris/htdocs/ualg.html),
  freely available for non-commercial educational use. The authors report that
  it preserves the original edition's pagination.
- Useful locations: Preliminaries, pp. 1–2 (sets, relations, functions);
  I §1 (orders and lattices); I §4 (equivalence relations and partitions);
  I §5 (closure operators); II §§1–3 (operations, algebras, subalgebras, generation).

**Fit:** a strong single-reference candidate for the progression through orders,
lattices, closure, and general operations. Its concise preliminaries suit a
knowledgeable audience.

**Limitation:** elementary set theory is assumed rather than developed
axiomatically. It gives less space to the opening sets/functions foundations
than Cohn does.

### Cohn — the strongest challenger for foundational continuity

P. M. Cohn, *Universal Algebra* (1981; D. Reidel, now available through
[Springer](https://link.springer.com/book/10.1007/978-94-009-8399-1)).

**Coverage:** “Sets and Mappings,” pp. 1–40, followed by “Algebraic Structures,”
pp. 41–107; later chapters include relational structures and models. Cohn
describes the intended audience as users of universal algebra, rather than
only specialists.

**Fit:** a particularly promising single reference for continuity from the
paper's elementary foundations into general algebraic structures.

**Limitation:** the opening includes set/class distinctions and axioms, more
foundational machinery than the paper probably needs to reproduce.

### Grätzer — the classical reference-work option

George Grätzer, *Universal Algebra*, second edition (1979), with updates in
the [2008 Springer edition](https://link.springer.com/book/10.1007/978-0-387-77487-9).

**Coverage:** basic concepts, subalgebras, homomorphisms, partial algebras,
constructions, free algebras, and model theory, with extensive appendices.

**Fit:** a strong candidate when classical reference-work depth is the priority.
The explicit treatment of partial algebras could be useful if operations that
are not everywhere defined become part of the mathematical development.

**Limitation:** much of the specialist material exceeds the paper's current
needs. Use selectively rather than adopting the overall organization.

### Clifford Bergman — a modern operations-first comparator

Clifford Bergman, *Universal Algebra: Fundamentals and Selected Topics*
(2012; [Chapman & Hall/CRC](https://www.routledge.com/Universal-Algebra-Fundamentals-and-Selected-Topics/Bergman/p/book/9780429108082)).

**Coverage:** operations and algebras, generated subalgebras, congruences, then
orders, lattices, closure operators, and Galois connections.

**Fit:** a useful modern alternative for organizing the exposition around
operations and their structural consequences.

**Limitation:** its destination is research in universal algebra, rather than
a comprehensive treatment of elementary sets and functions.

### Halmos — the focused set-theoretic foundation

Paul R. Halmos, *Naive Set Theory*
([Springer, Undergraduate Texts in Mathematics](https://link.springer.com/book/10.1007/978-1-4757-1645-0)).

**Coverage:** sets, relations, functions, images, inverses, composition,
families, and order. The stated aim limits philosophical and logical overhead.

**Fit:** a particularly direct reference for the opening sets–relations–functions
material, and a candidate to inspect for concise foundational exposition.

**Limitation:** not sufficient as the sole reference once general algebraic
operations and structures become central.

### Davey and Priestley — the ordered-structure foundation

B. A. Davey and H. A. Priestley, *Introduction to Lattices and Order*,
second edition (2002; [Cambridge University Press](https://www.cambridge.org/core/books/introduction-to-lattices-and-order/946458CB6638AF86D85BA00F5787F4F4)).

**Coverage:** ordered sets, lattices as both orders and algebras, Boolean
lattices, Galois connections, and fixed points.

**Fit:** especially relevant to the ordered and set-like side of the project;
a potential specialist reference if those notions dominate the development.

**Limitation:** does not replace a general sets/functions/algebra reference.

### Earlier comparison plan (superseded)

Retained as context for the earlier shortlist; use the classical-foundations
brief above for the current search.

For one principal reference, compare these three first:

1. **Cohn:** continuity from sets and mappings into algebraic structures.
2. **Burris–Sankappanavar:** the progression through lattices, closure, and
   general operations.
3. **Grätzer:** classical reference-work depth.

Keep Bergman as the modern operations-first alternative. Halmos and
Davey–Priestley are stronger candidates for narrower roles than for the full
single-book requirement. None of these choices removes the need for specialist
sources for later claims outside its coverage.

Before choosing, compare the same four notions in the finalists:

- Functions, images, and inverse images.
- Equivalence relations and quotients.
- Partial orders.
- Closure under operations and generated structures.

Assess whether each definition can be adopted with little additional
scaffolding, whether the conventions remain compatible across the four topics,
and whether the exposition is concise without hiding necessary assumptions.
The proposed next inspection is Cohn's first two chapters alongside the
corresponding opening sections of Burris–Sankappanavar; it is not yet a completed
comparison or an author-approved selection.

## Proposed presentation

Keep the mathematical argument self-contained and put an optional, compact
protocol correspondence in an appendix. Section-end protocol summaries are the
fallback if reading the mathematics alongside Python becomes a primary aim.
Interleave code only where it contributes something not already said by a
signature and its laws. This is a recommendation, not a settled constraint.

Separate three layers: mathematical carrier and laws, representation, and
implementation requirements. In particular, hashability belongs to the last
layer, not to the definition of a mathematical set or equality.

The characteristic-function viewpoint already in the draft is useful on its
own: a relation `R ⊆ X × X` corresponds to `χ_R : X × X → {0, 1}`, with
`χ_R(x, y) = 1 ⇔ (x, y) ∈ R`. This supplies a mathematical bridge toward
graded relations without needing code. Changing the codomain alone does not
specify which logical operations and laws a graded relation will use.

## Current review findings (not yet applied)

- **Hashing and equality:** the opening identification is incorrect. Equal
  hashable values must have equal hashes; equal hashes need not imply equal
  values. `__eq__` does not generally delegate to `__hash__`. A mathematical
  carrier need not have hashable representations. See the
  [Python data model](https://docs.python.org/3/reference/datamodel.html#object.__hash__).
- **Function image:** in the definition of `f(A)`, the existential variable must
  range over `A`, not `X`: `f(A) = {f(a) : a ∈ A}`. As written, it always yields
  `f(X)`.
- **Function signature:** `f : X → Y` specifies a domain/codomain constraint,
  not the function itself. Python annotations alone establish neither totality
  nor purity.
- **Preorders:** the induced equivalence and quotient-order construction are
  sound. Define `[a]` and `X / ∼` before use. The strict part of a preorder is
  also sound; clarify that *when that preorder is antisymmetric*, the induced
  equivalence reduces to equality, rather than referring to an unspecified
  partial order as giving the same strict relation.
- **Strict total order:** use `<`, not `≤`, as its symbol. For distinct `a, b`,
  comparability requires `a < b or b < a`; the current `a < b or b > a`
  repeats the same condition.
- **Closure:** keep the ambient set consistently `X` rather than switching to
  undefined `S`. The operations initially take inputs from `X`; `A ⊆ X` is the
  subset being tested for closure. Specify the family of operations on which
  the closure depends, e.g. `cl_Ω(A)`. For binary operations,
  `cl_Ω(A) = ⋂{B ⊆ X : A ⊆ B and ∀ω ∈ Ω, ω(B × B) ⊆ B}`.
  The subtraction/division examples work with the stated carriers; define
  `Q*` and `Z*` as the nonzero elements and write `cl_{/}(Z*) = Q*`.
- **Protocol illustrations:** `Relation` and `Equivalence` currently inherit
  only `typing.Hashable`, not `typing.Protocol`; their `X` also needs a Python
  binding. If retained, make their protocol status and operand types explicit.
  See the [typing specification](https://typing.python.org/en/latest/spec/protocol.html#merging-and-extending-protocols).
- **Structure and economy:** merge the duplicate “Relations” subsections.
  Remove prose that immediately restates a displayed law unless it adds an
  interpretation. Use “operation” for maps on a carrier and “closure operator”
  for the map on its power set, making their different domains explicit.

## Listing conventions to preserve

- Preserve the custom minted/mdframed/tcolorbox styling and deliberate whitespace.
- Display listings use LyX **Smallest** (`\scriptsize`), not Tiny (`\tiny`),
  and the requested trailing blank line.
- Inline listings should inherit context-relative font scaling and raising,
  without a fixed size override. The current inline insets again contain
  `fontsize={\scriptsize}`; this is a discrepancy to revisit if code is kept,
  not permission to change formatting in an unrelated pass.

Update agreed decisions only when the author settles them. Keep recommendations
and outstanding review findings distinguishable from authorial choices.
