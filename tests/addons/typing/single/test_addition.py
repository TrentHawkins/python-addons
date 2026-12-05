import typing

from addons.typing.operator.unary import Negation
from addons.typing.single.addition import AddCommutative, AddDivision, AddGroup, AddInvolution, AddMagma, AddMonoid, AddSemigroup


class TestAddMagma:

	def test_addition_is_required(self):
		assert AddMagma.__abstractmethods__ == frozenset({"__add__"})


class TestAddSemigroup:

	def test_associativity_adds_no_required_methods(self):
		assert issubclass(AddSemigroup, AddMagma)
		assert AddSemigroup.__abstractmethods__ == frozenset({"__add__"})


class TestAddMonoid:

	class Value(AddCommutative, AddMonoid):

		def __init__(self, value: frozenset[str]):
			self.value = value

		def __add__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(self.value | other.value)

		@classmethod
		def min(cls) -> typing.Self:
			return cls(frozenset())

	def test_addition_and_identity_are_required(self):
		assert issubclass(AddMonoid, AddSemigroup)
		assert AddMonoid.__abstractmethods__ == frozenset({"__add__", "min"})

	def test_sum_with_explicit_identity(self):
		a, b = self.Value(frozenset({"a"})), self.Value(frozenset({"b"}))
		zero = self.Value.min()

		assert sum([], start = zero) is zero
		assert sum([a, b], start = zero).value == frozenset({"a", "b"})


class TestAddInvolution:

	def test_only_negation_is_required(self):
		assert issubclass(AddInvolution, Negation)
		assert AddInvolution.__abstractmethods__ == frozenset({"__neg__"})


class TestAddDivision:

	def test_addition_and_identity_remain_required(self):
		assert AddDivision.__abstractmethods__ == frozenset({"__add__", "min"})
		assert not issubclass(AddDivision, AddMonoid)
		assert not issubclass(AddDivision, AddInvolution)


class TestAddGroup:

	class Value(AddGroup):

		def __init__(self, value: int):
			self.value = value

		def __sub__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(self.value - other.value)

		@classmethod
		def min(cls) -> typing.Self:
			return cls(0)

	def test_identity_is_required_without_picking_a_cycle_hook(self):
		assert issubclass(AddGroup, AddInvolution)
		assert AddGroup.__abstractmethods__ == frozenset({"min"})

	def test_subtraction_and_identity_ground_the_cycle(self):
		a, b = self.Value(2), self.Value(3)

		assert (a + b).value == 5
		assert (-a).value == -2
		assert (-(-a)).value == a.value
		assert (a + (-a)).value == ((-a) + a).value == self.Value.min().value
