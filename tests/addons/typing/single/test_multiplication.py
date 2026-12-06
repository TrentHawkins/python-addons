import typing

import pytest

from addons.typing.operator.unary import Inversion
from addons.typing.single.multiplication import MulDivision, MulGroup, MulInvolution, MulMagma, MulMonoid, MulSemiGroup


class TestMulSemigroup:

	def test_associativity_adds_no_required_methods(self):
		assert issubclass(MulSemiGroup, MulMagma)
		assert MulSemiGroup.__abstractmethods__ == frozenset({"__mul__"})


class TestMulMonoid:

	def test_multiplication_and_identity_are_required(self):
		assert issubclass(MulMonoid, MulSemiGroup)
		assert MulMonoid.__abstractmethods__ == frozenset({"__mul__", "mid"})


class TestMulInvolution:

	def test_only_inversion_is_required(self):
		assert issubclass(MulInvolution, Inversion)
		assert MulInvolution.__abstractmethods__ == frozenset({"__invert__"})


class TestMulDivision:

	def test_multiplication_and_identity_remain_required(self):
		assert MulDivision.__abstractmethods__ == frozenset({"__mul__", "mid"})
		assert not issubclass(MulDivision, MulMonoid)
		assert not issubclass(MulDivision, MulInvolution)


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

	def test_identity_is_required_without_picking_a_cycle_hook(self):
		assert issubclass(MulGroup, MulInvolution)
		assert MulGroup.__abstractmethods__ == frozenset({"mid"})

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
		assert (~(~b)).entries == b.entries
		assert (a * e).entries == (e * a).entries == a.entries
		assert (b * (~b)).entries == ((~b) * b).entries == e.entries
