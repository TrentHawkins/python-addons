import abc
import typing

from ..operator.nullary import Half
from ..operator.unary import Inversion
from ..operator.binary import Division


class MulMagma(abc.ABC):

	@abc.abstractmethod
	def __mul__(self, other: typing.Self, /) -> typing.Self:
		return NotImplemented


class MulCommutative(MulMagma, abc.ABC):

	def __rmul__(self, other: typing.Self, /) -> typing.Self:
		if isinstance(other, type(self)):
			return self * other

		return NotImplemented


class MulSemiGroup(MulMagma, abc.ABC):

	...


class MulMonoid(MulSemiGroup, Half, abc.ABC):

	@abc.abstractmethod
	def __mul__(self, other: typing.Self, /) -> typing.Self:
		if other == self.mid():
			return self

		return super().__mul__(other)


class MulInvolution(Inversion, abc.ABC):

	...


class MulDivision(MulMagma, Half, Division, Inversion, abc.ABC):

	def __truediv__(self, other: typing.Self, /) -> typing.Self:
		return self * ~other

	def __invert__(self, /) -> typing.Self:
		return self.mid() / self


class MulGroup(MulMonoid, MulDivision, MulInvolution, abc.ABC):

	def __mul__(self, other: typing.Self, /) -> typing.Self:
		return self / ~other
