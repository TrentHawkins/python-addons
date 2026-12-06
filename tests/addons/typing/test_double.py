from fractions import Fraction
from itertools import product
import typing

import pytest

from addons.typing.double import StrongBiMonoid, DivisionRing, Field, Ring, SemiRing
from addons.typing.single.addition import AddInvolution
from addons.typing.single.multiplication import MulGroup, MulInvolution


class TestStrongBiMonoid:

	class Residue(StrongBiMonoid):

		"""Maximum as addition, with multiplication modulo three."""

		def __init__(self, value: int):
			self.value = value % 3

		@classmethod
		def min(cls) -> typing.Self:
			return cls(0)

		@classmethod
		def mid(cls) -> typing.Self:
			return cls(1)

		def __add__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(max(self.value, other.value))

		def __mul__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(self.value * other.value)

	residues = tuple(map(Residue, range(3)))

	def test_only_the_two_operations_and_identities_are_required(self):
		assert StrongBiMonoid.__abstractmethods__ == frozenset({"__add__", "__mul__", "min", "mid"})

	def test_identities_and_zero_absorption(self):
		zero, one = self.Residue.min(), self.Residue.mid()

		for a in self.residues:
			assert (a + zero).value == (zero + a).value == a.value
			assert (a * one).value == (one * a).value == a.value
			assert (a * zero).value == (zero * a).value == zero.value

	def test_both_operations_are_associative_and_addition_is_commutative(self):
		for a, b, c in product(self.residues, repeat = 3):
			assert ((a + b) + c).value == (a + (b + c)).value
			assert ((a * b) * c).value == (a * (b * c)).value
			assert (a + b).value == (b + a).value

	def test_multiplication_need_not_distribute_over_addition(self):
		_, one, two = self.residues

		assert (two * (one + two)).value == 1
		assert (two * one + two * two).value == 2


class TestSemiring:

	class Natural(SemiRing):

		def __init__(self, value: int):
			if value < 0:
				raise ValueError(value)

			self.value = value

		@classmethod
		def min(cls) -> typing.Self:
			return cls(0)

		@classmethod
		def mid(cls) -> typing.Self:
			return cls(1)

		def __add__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(self.value + other.value)

		def __mul__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(self.value * other.value)

	def test_only_the_two_operations_and_identities_are_required(self):
		assert issubclass(SemiRing, StrongBiMonoid)
		assert SemiRing.__abstractmethods__ == frozenset({"__add__", "__mul__", "min", "mid"})

	def test_addition_is_commutative_and_its_identity_absorbs_multiplication(self):
		a, b = self.Natural(2), self.Natural(3)
		zero = self.Natural.min()

		assert (a + b).value == (b + a).value == 5
		assert (a * zero).value == (zero * a).value == zero.value

	def test_multiplication_distributes_on_both_sides(self):
		a, b, c = self.Natural(2), self.Natural(3), self.Natural(4)

		assert (a * (b + c)).value == (a * b + a * c).value == 14
		assert ((a + b) * c).value == (a * c + b * c).value == 20


class TestRing:

	class Integer(Ring):

		def __init__(self, value: int):
			self.value = value

		@classmethod
		def min(cls) -> typing.Self:
			return cls(0)

		@classmethod
		def mid(cls) -> typing.Self:
			return cls(1)

		def __sub__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(self.value - other.value)

		def __mul__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(self.value * other.value)

	def test_requires_multiplication_and_both_identities(self):
		assert issubclass(Ring, SemiRing)
		assert Ring.__abstractmethods__ == frozenset({"__mul__", "min", "mid"})

	def test_inherited_addition_composes_with_multiplication(self):
		a, b, c = self.Integer(2), self.Integer(3), self.Integer(-4)

		assert (a * (b + c)).value == (a * b + a * c).value == -2
		assert ((a + b) * c).value == (a * c + b * c).value == -20
		assert (a + self.Integer.min()).value == a.value
		assert (a * self.Integer.mid()).value == a.value


class TestDivisionRing:

	def test_multiplication_remains_required(self):
		assert not issubclass(DivisionRing, MulGroup)
		assert DivisionRing.__abstractmethods__ == frozenset({"__mul__", "min", "mid"})


class TestField:

	class Rational(Field):

		def __init__(self, value: Fraction | int):
			self.value = Fraction(value)

		@classmethod
		def min(cls) -> typing.Self:
			return cls(0)

		@classmethod
		def mid(cls) -> typing.Self:
			return cls(1)

		def __sub__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(self.value - other.value)

		def __mul__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(self.value * other.value)

	class ByInverse(Rational):

		def __invert__(self, /) -> typing.Self:
			return type(self)(1 / self.value)

	class ByDivision(Rational):

		def __truediv__(self, other: typing.Self, /) -> typing.Self:
			return type(self)(self.value / other.value)

	def test_multiplication_remains_required(self):
		assert Field.__abstractmethods__ == frozenset({"__mul__", "min", "mid"})

	def test_only_additive_inversion_is_total(self):
		assert issubclass(Field, AddInvolution)
		assert not issubclass(Field, MulInvolution)

	@pytest.mark.parametrize("cls", (ByInverse, ByDivision))
	def test_division_and_reciprocal_can_ground_each_other(self, cls: type[Rational]):
		a, b = cls(2), cls(3)
		identity = cls.mid()

		assert (a / b).value == Fraction(2, 3)
		assert (b * ~b).value == identity.value == 1
		assert (a * b).value == (b * a).value == 6

	@pytest.mark.parametrize("cls", (ByInverse, ByDivision))
	def test_zero_is_a_value_but_not_a_valid_divisor(self, cls: type[Rational]):
		zero, a = cls.min(), cls(3)

		assert (zero * a).value == (a * zero).value == (zero / a).value == 0

		with pytest.raises(ZeroDivisionError):
			_ = a / zero

		with pytest.raises(ZeroDivisionError):
			_ = ~zero
