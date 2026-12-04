import typing

import pytest

from addons.typing.operator.single import (
	AddCommutative,
	AddDivision,
	AddGroup,
	AddIdentity,
	AddMagma,
	AddMonoid,
	MulDivision,
	MulGroup,
	MulIdentity,
	MulMonoid,
)


class TestAddMagma:

	def test_addition_is_required(self):
		assert AddMagma.__abstractmethods__ == frozenset({"__add__"})


class TestAddIdentity:

	def test_does_not_require_addition(self):
		assert AddIdentity.__abstractmethods__ == frozenset({"min"})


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
		assert AddMonoid.__abstractmethods__ == frozenset({"__add__", "min"})

	def test_sum_with_explicit_identity(self):
		a, b = self.Value(frozenset({"a"})), self.Value(frozenset({"b"}))
		zero = self.Value.min()

		assert sum([], start = zero) is zero
		assert sum([a, b], start = zero).value == frozenset({"a", "b"})


class TestAddDivision:

	def test_addition_and_identity_remain_required(self):
		assert AddDivision.__abstractmethods__ == frozenset({"__add__", "min"})
		assert not issubclass(AddDivision, AddMonoid)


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
		assert AddGroup.__abstractmethods__ == frozenset({"min"})

	def test_subtraction_and_identity_ground_the_cycle(self):
		a, b = self.Value(2), self.Value(3)

		assert (a + b).value == 5
		assert (-a).value == -2


class TestMulIdentity:

	def test_does_not_require_multiplication(self):
		assert MulIdentity.__abstractmethods__ == frozenset({"mid"})


class TestMulDivision:

	def test_multiplication_and_identity_remain_required(self):
		assert MulDivision.__abstractmethods__ == frozenset({"__mul__", "mid"})
		assert not issubclass(MulDivision, MulMonoid)


class TestMulGroup:

	class Permutation(MulGroup):

		def __init__(self, entries: tuple[int, ...]):
			self.entries = entries

		@classmethod
		def mid(cls) -> typing.Self:
			return cls((0, 1, 2))

		def multiply(self, other: typing.Self, /) -> typing.Self:
			return type(self)(tuple(self.entries[i] for i in other.entries))

		def divide(self, other: typing.Self, /) -> typing.Self:
			return type(self)(tuple(self.entries[other.entries.index(i)] for i in range(3)))

		def invert(self, /) -> typing.Self:
			return type(self)(tuple(self.entries.index(i) for i in range(3)))

	@pytest.mark.parametrize("hooks", (
		pytest.param({"__truediv__": Permutation.divide}, id = "division"),
		pytest.param({"__mul__": Permutation.multiply, "__truediv__": Permutation.divide}, id = "product-division"),
		pytest.param({"__mul__": Permutation.multiply, "__invert__": Permutation.invert}, id = "product-inverse"),
		pytest.param({"__truediv__": Permutation.divide, "__invert__": Permutation.invert}, id = "division-inverse"),
	))
	def test_hook_choices_preserve_operand_order(self, hooks: dict[str, typing.Callable[..., Permutation]]):
		cls: type[TestMulGroup.Permutation] = type("Grounded", (self.Permutation,), hooks)
		a, b = cls((1, 0, 2)), cls((1, 2, 0))
		e = cls.mid()

		assert (a * b).entries == (0, 2, 1)
		assert (b * a).entries == (2, 1, 0)
		assert (a / b).entries == (2, 1, 0)
		assert (~b).entries == (2, 0, 1)
		assert (a * e).entries == (e * a).entries == a.entries
