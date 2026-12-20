"""The native LyX-to-Markdown conversion rules."""

from pathlib import Path

import pytest

from docs.lyx2md import ConversionError, Markdown, code_span, fence, main, options


class TestMarkdown:

	@staticmethod
	def document(path: Path, body: str, settings: str = "") -> Path:
		path.write_text("#LyX 2.5 created this file.\n" + settings + "\n\\begin_body\n" + body + "\n\\end_body\n", encoding = "utf-8")

		return path

	def test_paragraphs_and_box_boundaries(self, tmp_path: Path):
		path = self.document(tmp_path / "example.lyx", r"""
\begin_layout Standard
Let 
\begin_inset Formula $A$
\end_inset

 be a set,
 called a 
\emph on
carrier
\emph default
.
\end_layout
\begin_layout Standard
\begin_inset Box Shaded
status open

\begin_layout Plain Layout
Its powerset is
\begin_inset Formula
\[
\{B\mid B\subseteq A\}
\]

\end_inset

 with the usual notation.
\end_layout
\begin_layout Plain Layout
Another paragraph.
\end_layout
\end_inset
\end_layout
""")
		assert Markdown().convert(path) == (
			"Let $A$ be a set, called a *carrier*.\n\n"
			"Its powerset is\n\n$$\n\\{B\\mid B\\subseteq A\\}\n$$\n\n"
			"with the usual notation.\n\nAnother paragraph.\n"
		)

	def test_code_uses_language_and_preserves_indentation(self, tmp_path: Path):
		path = self.document(tmp_path / "code.lyx", r"""
\begin_layout Standard
The 
\begin_inset listings
lstparams "language=Python"
inline true
\begin_layout Plain Layout
isinstance(x,
 A)
\end_layout
\end_inset
 test:
\begin_inset listings
lstparams "language=Python"
inline false
\begin_layout Plain Layout
class A:
\end_layout
\begin_layout Plain Layout
\end_layout
\begin_layout Plain Layout
	def method(self):
\end_layout
\begin_layout Plain Layout
		...
\end_layout
\end_inset
\end_layout
""")
		assert Markdown().convert(path) == "The `isinstance(x, A)` test:\n\n```python\nclass A:\n\n\tdef method(self):\n\t\t...\n```\n"

	def test_child_documents_and_selected_source(self, tmp_path: Path):
		child = tmp_path / "child"
		child.mkdir()
		(child / "example.py").write_text("# omitted\nclass A:\n\n\t...\n\nclass B:\n\t...\n", encoding = "utf-8")
		self.document(child / "child.lyx", r"""
\begin_layout Section
Child
\end_layout
\begin_layout Standard
\begin_inset CommandInset include
LatexCommand inputminted
filename "example.py"
lstparams "language=Python,rangestartstringline={class A},rangestopbeforestringline={class B}"
\end_inset
\end_layout
""", r'\listings_params "stripnl=true"')
		path = self.document(tmp_path / "main.lyx", r"""
\begin_layout Title
Parent
\end_layout
\begin_layout Standard
\begin_inset CommandInset include
LatexCommand include
filename "child/child.lyx"
\end_inset
\end_layout
""")
		assert Markdown().convert(path) == "# Parent\n\n## Child\n\n```python\nclass A:\n\n\t...\n```\n"

	def test_missing_source_marker_fails(self, tmp_path: Path):
		(tmp_path / "example.py").write_text("class A: ...\n", encoding = "utf-8")
		path = self.document(tmp_path / "example.lyx", r"""
\begin_layout Standard
\begin_inset CommandInset include
LatexCommand inputminted
filename "example.py"
lstparams "language=Python,rangestartstringline={class B}"
\end_inset
\end_layout
""")

		with pytest.raises(ConversionError, match = "start marker not found"):
			Markdown().convert(path)

	def test_list_labels_and_nesting(self, tmp_path: Path):
		path = self.document(tmp_path / "lists.lyx", r"""
\begin_layout Enumerate
First
\end_layout
\begin_deeper
\begin_layout Description
ordered
\begin_inset space ~
\end_inset
pair a pair of objects
\end_layout
\begin_layout Labeling
label explanation
\end_layout
\end_deeper
\begin_layout Enumerate
Second
\end_layout
\begin_layout Standard
Paragraph.
\end_layout
""")
		assert Markdown().convert(path) == "1. First\n   - **ordered pair** a pair of objects\n   - *label* explanation\n1. Second\n\nParagraph.\n"

	def test_lists_inside_definition_remain_top_level(self, tmp_path: Path):
		path = self.document(tmp_path / "lists.lyx", r"""
\begin_layout Definition
Conditions:
\end_layout
\begin_deeper
\begin_layout Itemize
One
\end_layout
\begin_layout Itemize
Two
\end_layout
\end_deeper
""")
		assert Markdown().convert(path) == "Conditions:\n\n- One\n- Two\n"

	def test_macro_expansion_is_local_to_mathematics(self, tmp_path: Path):
		path = self.document(tmp_path / "math.lyx", r"""
\begin_layout Standard
\begin_inset FormulaMacro
\newcommand{\dom}{\operatorname{dom}}
{\mathrm{dom}}
\end_inset
\begin_inset FormulaMacro
\newcommand{\pair}[2]{(#1,#2)}
\end_inset
\end_layout
\begin_layout Standard
\begin_inset Formula $\pair{\dom f}{\pair{a}{b}}$
\end_inset
 and 
\begin_inset Formula $\mathds{1}_{\boxempty}$
\end_inset
.
\begin_inset Formula
\begin{gather*}
x\boxslash y
\end{gather*}
\end_inset
\begin_inset listings
inline true
\begin_layout Plain Layout
\backslash
dom
\end_layout
\end_inset
\end_layout
""")
		assert Markdown().convert(path) == (
			r"$(\operatorname{dom} f,(a,b))$ and $\text{𝟙}_{\mathrel{\square}}$." "\n\n"
			"$$\n\\begin{gathered}\nx\\mathrel{\\not\\square} y\n\\end{gathered}\n$$\n\n"
			"`\\dom`\n"
		)

	def test_recursive_macro_fails(self, tmp_path: Path):
		path = self.document(tmp_path / "math.lyx", r"""
\begin_layout Standard
\begin_inset FormulaMacro
\newcommand{\recursive}{\recursive}
\end_inset
\begin_inset Formula $\recursive$
\end_inset
\end_layout
""")

		with pytest.raises(ConversionError, match = "recursive math macro"):
			Markdown().convert(path)

	def test_references_and_footnotes(self, tmp_path: Path):
		path = self.document(tmp_path / "refs.lyx", r"""
\begin_layout Standard
See 
\begin_inset CommandInset ref
LatexCommand formatted
reference "sec:later"
\end_inset
.
\end_layout
\begin_layout Section
Later
\end_layout
\begin_layout Section
\begin_inset CommandInset label
name "sec:later"
\end_inset
Later
\end_layout
\begin_layout Standard
A claim
\begin_inset Foot
\begin_layout Plain Layout
See 
\begin_inset CommandInset href
name "the source"
target "https://example.com/a b"
\end_inset
.
\end_layout
\end_inset
.
\end_layout
""")
		assert Markdown().convert(path) == (
			"See [Later](#later-1).\n\n# Later\n\n# Later\n\nA claim[^1].\n\n"
			"[^1]: See [the source](https://example.com/a%20b).\n"
		)

	def test_headerless_table_keeps_first_data_row(self, tmp_path: Path):
		path = self.document(tmp_path / "table.lyx", r"""
\begin_layout Standard
\begin_inset Tabular
<lyxtabular version="3" rows="1" columns="2">
<column alignment="right">
<column alignment="left">
<row>
<cell alignment="right">
\begin_inset Text
\begin_layout Plain Layout
reflexive
\end_layout
\end_inset
</cell>
<cell alignment="left">
\begin_inset Text
\begin_layout Plain Layout
\begin_inset Formula $x=x$
\end_inset
\end_layout
\end_inset
</cell>
</row>
</lyxtabular>
\end_inset
\end_layout
""")
		assert Markdown().convert(path) == "|  |  |\n| ---: | :--- |\n| reflexive | $x=x$ |\n"

	def test_cli_and_repeatability(self, tmp_path: Path):
		path = self.document(tmp_path / "source.lyx", "\\begin_layout Standard\nHello.\n\\end_layout")
		output = tmp_path / "result.md"
		compiler = Markdown()
		assert compiler.convert(path) == compiler.convert(path) == "Hello.\n"
		assert main([str(path), "-o", str(output), "--strict"]) == 0
		assert output.read_text(encoding = "utf-8") == "Hello.\n"

	def test_unknown_layout_is_a_list_item(self, tmp_path: Path):
		path = self.document(tmp_path / "unknown.lyx", "\\begin_layout CustomList\nItem\n\\end_layout")
		compiler = Markdown()
		assert compiler.convert(path) == "- Item\n"
		assert len(compiler.warnings) == 1
		assert main([str(path), "--strict", "-o", str(tmp_path / "result.md")]) == 1
		assert not (tmp_path / "result.md").exists()

	def test_literal_delimiters(self):
		assert code_span("a`b") == "``a`b``"
		assert fence("```example\n```", "markdown") == "````markdown\n```example\n```\n````"
		assert options("language=Python,rangestartstringline={def f(a, b)},stripnl=true") == {
			"language": "Python", "rangestartstringline": "def f(a, b)", "stripnl": "true",
		}
