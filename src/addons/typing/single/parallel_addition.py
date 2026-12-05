import abc
import typing


class ParMagma(abc.ABC):

	@abc.abstractmethod
	def __matmul__(self, other: typing.Self, /) -> typing.Self:
		return NotImplemented


class ParCommutative(ParMagma, abc.ABC):

	def __rmatmul__(self, other: typing.Self, /) -> typing.Self:
		if isinstance(other, type(self)):
			return self @ other

		return NotImplemented


class ParIdentity(abc.ABC):

	@classmethod
	@abc.abstractmethod
	def max(cls) -> typing.Self:
		...


class ParMonoid(ParMagma, ParIdentity, abc.ABC):

	@abc.abstractmethod
	def __matmul__(self, other: typing.Self, /) -> typing.Self:
		if other == self.max():
			return self

		return super().__matmul__(other)
