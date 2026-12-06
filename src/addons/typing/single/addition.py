import abc
import typing

from ..operator.nullary import Zero
from ..operator.unary import Negation
from ..operator.binary import Difference


class AddMagma(abc.ABC):

	@abc.abstractmethod
	def __add__(self, other: typing.Self, /) -> typing.Self:
		return NotImplemented


class AddCommutative(AddMagma, abc.ABC):

	def __radd__(self, other: typing.Self, /) -> typing.Self:
		if isinstance(other, type(self)):
			return self + other

		return NotImplemented


class AddSemiGroup(AddMagma, abc.ABC):

	...


class AddMonoid(AddSemiGroup, Zero, abc.ABC):

	@abc.abstractmethod
	def __add__(self, other: typing.Self, /) -> typing.Self:
		if other == self.min():
			return self

		return super().__add__(other)


class AddInvolution(Negation, abc.ABC):

	...


class AddDivision(AddMagma, Zero, Difference, Negation, abc.ABC):

	def __sub__(self, other: typing.Self, /) -> typing.Self:
		return self + -other

	def __neg__(self, /) -> typing.Self:
		return self.min() - self


class AddGroup(AddMonoid, AddDivision, AddInvolution, abc.ABC):

	def __add__(self, other: typing.Self, /) -> typing.Self:
		return self - -other
