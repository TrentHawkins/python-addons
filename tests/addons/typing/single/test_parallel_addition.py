from itertools import product
import typing

from addons.typing.operator.binary import Difference
from addons.typing.operator.nullary import Full
from addons.typing.single.addition import AddMonoid
from addons.typing.single.parallel_addition import ParMagma, ParMonoid, ParSemigroup


class TestParMagma:

	def test_parallel_addition_is_required(self):
		assert ParMagma.__abstractmethods__ == frozenset({"__matmul__"})


class TestParSemigroup:

	def test_associativity_adds_no_required_methods(self):
		assert issubclass(ParSemigroup, ParMagma)
		assert ParSemigroup.__abstractmethods__ == frozenset({"__matmul__"})


class TestParMonoid:

	class Edge(AddMonoid, ParMonoid, Difference):

		"""The two endpoint weights, with logical difference."""

		def __init__(self, present: bool):
			self.present = present

		@classmethod
		def min(cls) -> typing.Self:
			return cls(True)

		@classmethod
		def max(cls) -> typing.Self:
			return cls(False)

		def __eq__(self, other: object, /) -> bool:
			return isinstance(other, TestParMonoid.Edge) and self.present == other.present

		def __add__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(self.present and other.present)

		def __matmul__(self, other: typing.Self, /) -> typing.Self:
			result = super().__matmul__(other)

			if result is not NotImplemented:
				return result

			return ~(~self + ~other)

		def __sub__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(self.present and not other.present)

		def __invert__(self, /) -> typing.Self:
			return type(self)(not self.present)

	endpoints = (Edge.min(), Edge.max())

	def test_only_parallel_addition_and_its_identity_are_required(self):
		assert issubclass(ParMonoid, ParSemigroup)
		assert issubclass(ParMonoid, Full)
		assert ParMonoid.__abstractmethods__ == frozenset({"__matmul__", "max"})

	def test_endpoints_exchange_identity_and_absorber_roles(self):
		present, absent = self.endpoints

		for edge in self.endpoints:
			assert present + edge == edge + present == edge
			assert absent + edge == edge + absent == absent
			assert edge @ absent is edge
			assert absent @ edge == edge
			assert present @ edge == edge @ present == present

	def test_parallel_addition_is_associative(self):
		for a, b, c in product(self.endpoints, repeat = 3):
			assert (a @ b) @ c == a @ (b @ c)

	def test_logical_difference_does_not_have_to_undo_addition(self):
		present, absent = self.endpoints
		difference = present - absent

		assert difference == present
		assert present - present == absent
		assert difference + absent == absent != present
