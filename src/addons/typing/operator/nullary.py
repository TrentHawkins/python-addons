import abc
import typing


class Zero(abc.ABC):

	@classmethod
	@abc.abstractmethod
	def min(cls) -> typing.Self:
		...


class Half(abc.ABC):

	@classmethod
	@abc.abstractmethod
	def mid(cls) -> typing.Self:
		...


class Full(abc.ABC):

	@classmethod
	@abc.abstractmethod
	def max(cls) -> typing.Self:
		...
