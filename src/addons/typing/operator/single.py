import abc
import typing


class AddMagma(abc.ABC):

	@abc.abstractmethod
	def __add__(self, other: typing.Self, /) -> typing.Self:
		return NotImplemented


class AddCommutative(AddMagma, abc.ABC):

	def __radd__(self, other: typing.Self, /) -> typing.Self:
		if isinstance(other, type(self)):
			return self + other

		return NotImplemented


class AddIdentity(abc.ABC):

	@classmethod
	@abc.abstractmethod
	def min(cls) -> typing.Self:
		...


class AddMonoid(AddMagma, AddIdentity, abc.ABC):

	@abc.abstractmethod
	def __add__(self, other: typing.Self, /) -> typing.Self:
		if other == self.min():
			return self

		return super().__add__(other)


class AddDivision(AddMagma, AddIdentity, abc.ABC):

	def __sub__(self, other: typing.Self, /) -> typing.Self:
		return self + -other

	def __neg__(self, /) -> typing.Self:
		return self.min() - self


class AddGroup(AddMonoid, AddDivision, abc.ABC):

	def __add__(self, other: typing.Self, /) -> typing.Self:
		return self - -other


class MulMagma(abc.ABC):

	@abc.abstractmethod
	def __mul__(self, other: typing.Self, /) -> typing.Self:
		return NotImplemented


class MulCommutative(MulMagma, abc.ABC):

	def __rmul__(self, other: typing.Self, /) -> typing.Self:
		if isinstance(other, type(self)):
			return self * other

		return NotImplemented


class MulIdentity(abc.ABC):

	@classmethod
	@abc.abstractmethod
	def mid(cls) -> typing.Self:
		...


class MulMonoid(MulMagma, MulIdentity, abc.ABC):

	@abc.abstractmethod
	def __mul__(self, other: typing.Self, /) -> typing.Self:
		if other == self.mid():
			return self

		return super().__mul__(other)


class MulDivision(MulMagma, MulIdentity, abc.ABC):

	def __truediv__(self, other: typing.Self, /) -> typing.Self:
		return self * ~other

	def __invert__(self, /) -> typing.Self:
		return self.mid() / self


class MulGroup(MulMonoid, MulDivision, abc.ABC):

	def __mul__(self, other: typing.Self, /) -> typing.Self:
		return self / ~other
