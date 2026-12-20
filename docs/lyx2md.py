"""Compile the paper's native LyX structure to Markdown, without running TeX."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from textwrap import indent
from urllib.parse import quote


HEADINGS = {
	"Title": 0,
	"Part": 1,
	"Chapter": 1,
	"Section": 1,
	"Subsection": 2,
	"Subsubsection": 3,
	"Minisec": 4,
	"Paragraph": 4,
	"Subparagraph": 5,
}
PARAGRAPHS = {
	"Standard", "Plain Layout", "Subtitle", "Abstract", "Author", "Date",
	"Definition", "Theorem", "Lemma", "Proposition", "Corollary", "Remark",
	"Example", "Proof", "Caption", "Quote", "Quotation", "Center",
}
LISTS = {"Enumerate": "1. ", "Itemize": "- ", "Description": "- ", "Labeling": "- ", "List": "- "}
LANGUAGES = {"c++": "cpp", "c#": "csharp", "shell": "bash", "none": "", "text": "text"}

# Only mathematical substitutions, never substitutions in prose or source code.
MATH_RULES = {
	r"\mathds{1}": r"\text{𝟙}",
	r"\mathds": r"\mathbb",
	r"\boxempty": r"\mathrel{\square}",
	r"\boxslash": r"\mathrel{\not\square}",
}
DISPLAY_ENVIRONMENTS = {"align": "aligned", "gather": "gathered", "alignat": "alignedat"}


class ConversionError(ValueError):
	...


@dataclass(eq = False)
class Node:
	kind: str
	name: str
	children: list[str | Node]
	path: Path
	line: int

	def field(self, name: str, default: str = "") -> str:
		for child in self.children:
			if isinstance(child, Node):
				break

			if child.startswith(name + " "):
				value = child[len(name) + 1:]

				if value.startswith('"') and value.endswith('"'):
					value = re.sub(r'\\(["\\])', r"\1", value[1:-1])

				return value

		return default

	def nodes(self):
		return (child for child in self.children if isinstance(child, Node))

	def walk(self):
		"""Traverse descendants in their document order."""
		for child in self.nodes():
			yield child
			yield from child.walk()

	def error(self, message: str) -> ConversionError:
		return ConversionError(f"{self.path}:{self.line}: {message}")


def parse(path: Path) -> tuple[Node, str]:
	"""Read the recursive layout/inset structure; physical line wraps are not paragraphs."""
	lines = path.read_text(encoding = "utf-8").splitlines()
	root = Node("document", "", [], path, 1)
	stack = [root]
	settings = ""
	in_body = False

	for number, line in enumerate(lines, 1):
		if not in_body:
			if line.startswith(r"\listings_params "):
				settings = line.split(" ", 1)[1].strip('"')

			if line == r"\begin_body":
				in_body = True

			continue

		if line == r"\end_body":
			if len(stack) != 1:
				raise stack[-1].error("unclosed structure")

			return root, settings

		if match := re.fullmatch(r"\\begin_(layout|inset|deeper)(?: (.*))?", line):
			kind, name = match.groups()
			child = Node(kind, name or "", [], path, number)
			stack[-1].children.append(child)
			stack.append(child)
		elif match := re.fullmatch(r"\\end_(layout|inset|deeper)", line):
			if stack[-1].kind != match[1]:
				raise stack[-1].error(f"unexpected {line} at line {number}")

			stack.pop()
		else:
			stack[-1].children.append(line)

	raise root.error("missing document body or end of body")


def options(text: str) -> dict[str, str]:
	"""Split LyX listing parameters without splitting commas inside TeX groups."""
	result: dict[str, str] = {}
	depth = start = 0

	for index, char in enumerate(text + ","):
		if char == "{":
			depth += 1
		elif char == "}":
			depth -= 1
		elif char == "," and depth == 0:
			key, _, value = text[start:index].strip().partition("=")

			if key:
				result[key.strip()] = value.strip().removeprefix("{").removesuffix("}") or "true"

			start = index + 1

	return result


def escape(text: str) -> str:
	return re.sub(r"([\\`*_\[\]<>$])", r"\\\1", text)


def code_span(code: str) -> str:
	if not code:
		return ""

	marker = "`" * (max((len(run) for run in re.findall(r"`+", code)), default = 0) + 1)
	code = code.replace("\n", " ")

	if code.strip() and (code.startswith(("`", " ")) or code.endswith(("`", " "))):
		code = " " + code + " "

	return marker + code + marker


def fence(code: str, language: str = "") -> str:
	marker = "`" * max(3, max((len(run) for run in re.findall(r"`+", code)), default = 0) + 1)
	return f"{marker}{language}\n{code}\n{marker}"


def block(text: str) -> str:
	return f"\n\n{text}\n\n" if text else ""


def slug(text: str) -> str:
	return re.sub(r"[^\w -]", "", text.lower()).replace(" ", "-")


def group(text: str, start: int) -> tuple[str, int]:
	"""Read one braced TeX argument, including any nested or escaped groups."""
	match = re.match(r"\s*\{", text[start:])

	if not match:
		raise ConversionError("expected a braced macro argument")

	first = start + match.end()
	depth = 1
	index = first

	while index < len(text):
		char = text[index]

		if char == "\\":
			index += 2
			continue

		if char == "{":
			depth += 1
		elif char == "}":
			depth -= 1

			if not depth:
				return text[first:index], index + 1

		index += 1

	raise ConversionError("unclosed macro argument")


class Markdown:
	"""The deliberately small conversion rulebook for these documents."""

	def __init__(self):
		self.settings: dict[Path, dict[str, str]] = {}
		self.macros: dict[str, tuple[int, str]] = {}
		self.references: dict[str, tuple[str, str]] = {}
		self.headings: dict[Node, tuple[int, str, str]] = {}
		self.notes: list[str] = []
		self.warnings: list[str] = []
		self.has_title = False

	def warn(self, node: Node, message: str):
		self.warnings.append(str(node.error(message)))

	def load(self, path: Path, parents: tuple[Path, ...] = ()) -> Node:
		path = path.resolve()

		if path in parents:
			raise ConversionError(f"cyclic child document: {path}")

		document, settings = parse(path)
		self.settings[path] = options(settings)

		for node in list(document.walk()):
			if node.name == "CommandInset include" and node.field("LatexCommand") in {"include", "input"}:
				child = self.load(path.parent / node.field("filename"), (*parents, path))
				node.kind, node.name, node.children = child.kind, child.name, child.children

		return document

	def macro(self, node: Node):
		# FormulaMacro also contains an optional LyX-only preview; only the
		# declaration is relevant to the mathematical output.
		text = next((child for child in node.children if isinstance(child, str) and child), "")
		match = re.match(r"\\(?:newcommand|renewcommand|providecommand)\*?\s*\{(\\[a-zA-Z]+)\}\s*(?:\[(\d+)\])?", text)

		if not match:
			raise node.error(f"unsupported macro declaration: {text}")

		try:
			body, end = group(text, match.end())
		except ConversionError as error:
			raise node.error(str(error)) from error

		if text[end:].strip():
			raise node.error(f"unsupported macro declaration: {text}")

		name, count = match.groups()
		definition = (int(count or 0), body)

		if definition[0] > 9 or any(int(m) > definition[0] for m in re.findall(r"#([1-9])", body)):
			raise node.error(f"invalid macro parameters: {name}")

		if name in self.macros and self.macros[name] != definition:
			raise node.error(f"conflicting definitions of {name}")

		self.macros[name] = definition

	def math(self, text: str, active: tuple[str, ...] = ()) -> str:
		parts: list[str] = []
		position = 0
		commands = re.compile(r"\\(?:[a-zA-Z]+|.)")

		while match := commands.search(text, position):
			parts.append(text[position:match.start()])
			name = match[0]
			position = match.end()

			if name in self.macros:
				if name in active:
					raise ConversionError(f"recursive math macro: {name}")

				count, body = self.macros[name]
				arguments: list[str] = []

				for _ in range(count):
					argument, position = group(text, position)
					arguments.append(self.math(argument, active))

				body = re.sub(r"#([1-9])", lambda m: arguments[int(m[1]) - 1], body)
				replacement = self.math(body, (*active, name))
			elif name == r"\mathds" and (digit := re.match(r"\s*\{1\}", text[position:])):
				replacement = MATH_RULES[r"\mathds{1}"]
				position += digit.end()
			else:
				replacement = MATH_RULES.get(name, name)

			# Preserve TeX control-word boundaries when expanding a macro.
			if replacement != name and re.search(r"\\[a-zA-Z]+$", replacement) and re.match(r"[a-zA-Z]", text[position:]):
				replacement += " "

			parts.append(replacement)

		parts.append(text[position:])

		return "".join(parts)

	def formula(self, node: Node) -> str:
		text = "\n".join([node.name.removeprefix("Formula"), *(c for c in node.children if isinstance(c, str))]).strip()

		if text.startswith("$") and not text.startswith("$$") and text.endswith("$"):
			return "$" + self.math(text[1:-1].strip()) + "$"

		if text.startswith(r"\[") and text.endswith(r"\]"):
			text = text[2:-2].strip()
		elif text.startswith("$$") and text.endswith("$$"):
			text = text[2:-2].strip()
		elif match := re.fullmatch(r"\\begin\{([a-zA-Z]+)\*?\}\s*(.*?)\s*\\end\{\1\*?\}", text, re.S):
			name, content = match.groups()

			if name == "equation":
				text = content
			elif name in DISPLAY_ENVIRONMENTS:
				name = DISPLAY_ENVIRONMENTS[name]
				text = f"\\begin{{{name}}}\n{content}\n\\end{{{name}}}"

		return block("$$\n" + self.math(text) + "\n$$")

	def listing(self, node: Node) -> str:
		params = self.settings[node.path] | options(node.field("lstparams"))
		language = params.get("language", "").lower()
		code = "\n".join(self.paragraph(child, literal = True) for child in node.nodes() if child.kind == "layout")

		if node.name == "CommandInset include":
			path = node.path.parent / node.field("filename")
			language = language or {".py": "python", ".js": "javascript", ".sh": "bash"}.get(path.suffix, path.suffix[1:])
			lines = path.read_text(encoding = "utf-8").splitlines()
			start, stop = 0, len(lines)

			for key, offset in (("rangestartstringline", 0), ("rangestartafterstringline", 1)):
				if key in params:
					start = next((i + offset for i, line in enumerate(lines) if params[key] in line), -1)

					if start < 0:
						raise node.error(f"start marker not found in {path}: {params[key]}")

			for key, offset in (("rangestopstringline", 1), ("rangestopbeforestringline", 0)):
				if key in params:
					stop = next((i + offset for i in range(start, len(lines)) if params[key] in lines[i]), -1)

					if stop < 0:
						raise node.error(f"stop marker not found in {path}: {params[key]}")

			lines = lines[start:stop]
			code = "\n".join(lines[int(params.get("firstline", "1")) - 1:int(params["lastline"]) if "lastline" in params else None])

		if node.field("inline") == "true":
			return code_span(code)

		if params.get("stripnl") == "true":
			code = code.strip("\n")

		return block(fence(code, LANGUAGES.get(language, language)))

	def paragraph(self, node: Node, *, literal: bool = False) -> str:
		# In LyX a physical newline in a paragraph is a source wrap, whereas
		# a space-only line is actual text. Never strip individual text lines.
		parts: list[str] = []
		pending: list[str] = []
		styles: set[str] = set()

		def flush():
			text = "".join(pending)
			pending.clear()

			if parts and parts[-1].endswith("\n\n"):
				text = text.lstrip(" \t")

			content = text.strip()

			if content and styles:
				if "code" in styles:
					value = code_span(content)
				else:
					marker = "*" * (int("italic" in styles) + 2 * int("bold" in styles))
					value = marker + content + marker

				text = text[:len(text) - len(text.lstrip())] + value + text[len(text.rstrip()):]

			parts.append(text)

		for child in node.children:
			if isinstance(child, Node):
				text = self.inset(child)

				if text.startswith("\n\n"):
					flush()

					# Trim the boundary, never the indentation inside a block.
					while parts and not parts[-1].strip():
						parts.pop()

					if parts:
						parts[-1] = parts[-1].rstrip()

					parts.append(text)
				else:
					pending.append(text)

				continue

			if child.startswith("\\"):
				command, _, argument = child[1:].partition(" ")

				if command in {"emph", "shape", "series", "family"} and not literal:
					flush()
					style, enabled = {"emph": ("italic", argument == "on"), "shape": ("italic", argument in {"italic", "slanted"}), "series": ("bold", argument == "bold"), "family": ("code", argument == "typewriter")}[command]

					if enabled:
						styles.add(style)
					else:
						styles.discard(style)
				elif command == "backslash":
					pending.append("\\" if literal else r"\\")
				elif command == "SpecialChar":
					pending.append({r"\ldots{}": "…", r"\-": "", r"\textcompwordmark{}": ""}.get(argument, argument))
				elif command not in {"noun", "color", "size", "lang", "align", "noindent", "labelwidthstring", "paragraph_spacing", "bar"}:
					self.warn(node, f"unrecognized paragraph command: {child}")
			else:
				pending.append(child if literal or "code" in styles else escape(child))

		flush()
		text = "".join(parts)

		return text if literal else text.strip()

	def label(self, node: Node, text: str) -> str:
		if node.name not in {"Description", "Labeling", "List"}:
			return text

		# A LyX label extends to the first ordinary space; non-breaking spaces
		# and spaces inside an inline formula belong to the label itself.
		match = re.match(r"(?:\$(?:\\.|[^$])*\$|`[^`]*`|[^ $`\t\n])+", text)

		if not match:
			return text

		marker = "**" if node.name == "Description" else "*"

		return marker + match[0].replace("\u00a0", " ") + marker + text[match.end():]

	def sequence(self, node: Node) -> str:
		parts: list[str] = []
		previous = ""

		for child in node.nodes():
			if child.kind in {"deeper", "document"}:
				text = self.sequence(child)

				if text and child.kind == "deeper" and previous:
					separator = "\n" if text.startswith(("- ", "1. ")) else "\n\n"
					parts[-1] += separator + indent(text, " " * len(previous))
				elif text:
					parts.append(text)
					previous = ""

				continue

			text = self.paragraph(child) if child.kind == "layout" else self.inset(child).strip()

			if not text:
				continue

			marker = LISTS.get(child.name, "")

			if child.kind == "layout":
				if child in self.headings:
					level, _, _ = self.headings[child]
					text = "#" * level + " " + text
				elif child.name not in PARAGRAPHS and child.name not in LISTS:
					marker = "- "
					self.warn(child, f"unrecognized layout {child.name!r}; treated as a bullet item")

			if marker:
				text = marker + indent(self.label(child, text), " " * len(marker)).removeprefix(" " * len(marker))

				if previous:
					parts[-1] += "\n" + text
				else:
					parts.append(text)
			else:
				parts.append(text)

			previous = marker

		return "\n\n".join(parts)

	def table(self, node: Node) -> str:
		rows: list[list[str]] = []
		columns: list[str] = []
		borders: list[bool] = []
		cell = ""

		for child in node.children:
			if isinstance(child, Node):
				cell = self.sequence(child).replace("\n\n", "<br>").replace("\n", " ").replace("|", r"\|")
			elif child.startswith("<column "):
				alignment = re.search(r'\balignment="([a-z]+)"', child)
				columns.append({"left": ":---", "center": ":---:", "right": "---:"}.get(alignment[1] if alignment else "", "---"))
			elif child.startswith(("<row ", "<row>")):
				rows.append([])
			elif child.startswith("<cell "):
				cell = ""

				if len(rows) == 1:
					borders.append('bottomline="true"' in child)
			elif child == "</cell>":
				rows[-1].append(cell)

		if not rows:
			return ""

		if any(len(row) != len(columns) for row in rows):
			raise node.error("table has unsupported spanning or incomplete cells")

		header = bool(borders) and all(borders)

		if not header:
			rows.insert(0, [""] * len(columns))

		rows.insert(1, columns)

		return block("\n".join("| " + " | ".join(row) + " |" for row in rows))

	def reference(self, node: Node) -> str:
		links: list[str] = []

		for key in node.field("reference").split(","):
			key = key.strip()
			name, anchor = self.references.get(key, (key, ""))

			if key not in self.references:
				self.warn(node, f"unresolved reference: {key}")

			links.append(f"[{escape(name)}](#{anchor})" if anchor and node.field("nolink") != "true" else escape(name))

		return " and ".join(links)

	def inset(self, node: Node) -> str:
		name = node.name

		if node.kind == "document" or name.startswith(("Box ", "Float ", "Caption ")) or name == "Text":
			return block(self.sequence(node))
		if name == "FormulaMacro" or name == "CommandInset label" or name.startswith("Note "):
			return ""
		if name.startswith("Formula"):
			return self.formula(node)
		if name == "listings" or name == "CommandInset include" and node.field("LatexCommand") in {"inputminted", "lstinputlisting"}:
			return self.listing(node)
		if name == "CommandInset href":
			target = node.field("target")

			return f"[{escape(node.field('name') or target)}]({quote(target, safe = '/:#?&=%@+~,;!$')})"
		if name == "CommandInset ref":
			return self.reference(node)
		if name == "CommandInset line":
			return block("---")
		if name == "CommandInset toc":
			toc = ["**Contents**", ""]
			first = 2 if self.has_title else 1

			for level, title, anchor in self.headings.values():
				if first <= level < first + 3:
					toc.append("  " * (level - first) + f"- [{title}](#{anchor})")

			return block("\n".join(toc))
		if name == "Tabular":
			return self.table(node)
		if name == "Foot":
			self.notes.append(self.sequence(node))

			return f"[^{len(self.notes)}]"
		if name == "space ~":
			return "\u00a0"
		if name.startswith("space "):
			return " "
		if name.startswith("Newline "):
			return "  \n"
		if name == "ERT":
			self.warn(node, "raw TeX preserved as a display listing")

			return block(fence("\n".join(self.paragraph(child, literal = True) for child in node.nodes()), "latex"))

		if any(node.nodes()):
			self.warn(node, f"unrecognized inset {name!r}; preserving its paragraphs")

			return block(self.sequence(node))

		raise node.error(f"unsupported inset: {name}")

	def convert(self, path: Path) -> str:
		self.settings.clear()
		self.macros.clear()
		self.references.clear()
		self.headings.clear()
		self.notes.clear()
		self.warnings.clear()
		root = self.load(path)
		nodes = list(root.walk())
		self.has_title = any(node.kind == "layout" and node.name == "Title" for node in nodes)
		used: set[str] = set()

		for node in nodes:
			if node.name == "FormulaMacro":
				self.macro(node)

		for node in nodes:
			if node.kind == "layout" and node.name.rstrip("*") in HEADINGS:
				level = HEADINGS[node.name.rstrip("*")] + int(self.has_title)
				title = self.paragraph(node)
				base = slug(title)
				anchor = base
				index = 1

				while anchor in used:
					anchor = f"{base}-{index}"
					index += 1

				used.add(anchor)
				self.headings[node] = (max(1, min(6, level)), title, anchor)

				for child in node.nodes():
					if child.name == "CommandInset label":
						self.references[child.field("name")] = (title, anchor)

		for node in nodes:
			if node.name == "CommandInset label":
				key = node.field("name")
				kind, _, label = key.partition(":")
				name = (label or kind).replace("-", " ")

				if kind == "def":
					name = f"definition of {name}"
				elif kind == "tab":
					name = f"Table ({name})"

				self.references.setdefault(key, (name, ""))

		text = self.sequence(root)

		for number, note in enumerate(self.notes, 1):
			text += f"\n\n[^{number}]: " + indent(note, "    ").removeprefix("    ")

		return text.rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
	parser = argparse.ArgumentParser(description = __doc__)
	parser.add_argument("source", type = Path, help = "root or standalone LyX document")
	parser.add_argument("-o", "--output", type = Path, help = "Markdown file (default: standard output)")
	parser.add_argument("--strict", action = "store_true", help = "fail on unsupported structures instead of emitting warnings")
	args = parser.parse_args(argv)
	compiler = Markdown()

	try:
		text = compiler.convert(args.source)

		for warning in compiler.warnings:
			print(f"warning: {warning}", file = sys.stderr)

		if args.strict and compiler.warnings:
			return 1

		if args.output:
			if args.output.suffix.lower() != ".md":
				raise ConversionError("output must be a .md file")

			args.output.write_text(text, encoding = "utf-8")
		else:
			sys.stdout.write(text)
	except (OSError, ValueError) as error:
		print(f"error: {error}", file = sys.stderr)

		return 1

	return 0


if __name__ == "__main__":
	raise SystemExit(main())
