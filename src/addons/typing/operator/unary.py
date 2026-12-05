import abc
import typing


class Negation(abc.ABC):

	@abc.abstractmethod
	def __neg__(self, /) -> typing.Self:
		...


class Inversion(abc.ABC):

	@abc.abstractmethod
	def __invert__(self, /) -> typing.Self:
		...
