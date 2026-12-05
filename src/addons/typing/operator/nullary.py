import abc
import typing


class AddIdentity(abc.ABC):

	@classmethod
	@abc.abstractmethod
	def min(cls) -> typing.Self:
		...


class MulIdentity(abc.ABC):

	@classmethod
	@abc.abstractmethod
	def mid(cls) -> typing.Self:
		...
