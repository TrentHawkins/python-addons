import abc
import typing


from ..operator.nullary import Full


class ParMagma(abc.ABC):

	@abc.abstractmethod
	def __matmul__(self, other: typing.Self, /) -> typing.Self:
		return NotImplemented


class ParCommutative(ParMagma, abc.ABC):

	def __rmatmul__(self, other: typing.Self, /) -> typing.Self:
		if isinstance(other, type(self)):
			return self @ other

		return NotImplemented


class ParSemigroup(ParMagma, abc.ABC):

	...


class ParMonoid(ParSemigroup, Full, abc.ABC):

	@abc.abstractmethod
	def __matmul__(self, other: typing.Self, /) -> typing.Self:
		if other == self.max():
			return self

		return super().__matmul__(other)
