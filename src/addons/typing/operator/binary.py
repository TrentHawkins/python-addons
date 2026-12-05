import abc
import typing


class Difference(abc.ABC):

	@abc.abstractmethod
	def __sub__(self, other: typing.Self, /) -> typing.Self:
		return NotImplemented


class Division(abc.ABC):

	@abc.abstractmethod
	def __truediv__(self, other: typing.Self, /) -> typing.Self:
		return NotImplemented
