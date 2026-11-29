from __future__ import annotations


from math import gcd
from typing import Self


class Dist:

	__slots__ = (
		"numer",
		"denom",
	)

	numer: int
	denom: int


	def __new__(cls,
		numer: int = 0,
		denom: int = 1, /
	) -> Self:
		if numer < 0: raise ValueError
		if denom < 0: raise ValueError

		if not denom:
			numer = 1

		norm = gcd(
			numer,
			denom,
		)

		self = super().__new__(cls)

		super(Dist, self).__setattr__("numer", numer // norm)
		super(Dist, self).__setattr__("denom", denom // norm)

		return self

	def __setattr__(self, name: str, value: int) -> None: raise AttributeError
	def __delattr__(self, name: str            ) -> None: raise AttributeError

	def __float__(self) -> float:
		return self.denom / (self.numer + self.denom)

	def __hash__(self) -> int:
		return hash((self.numer, self.denom))

	def __add__(self, other: Dist, /) -> Self:
		cls = type(self)

		return cls(
			self.numer * other.denom + other.numer * self.denom,
			self.denom * other.denom,
		)

	def __matmul__(self, other: Dist, /) -> Self:
		return ~(~self + ~other)

	def __and__(self, other: Dist, /) -> Self:
		if not isinstance(other, Dist):
			return NotImplemented

		cls = type(self)

		return cls(
			self.numer * other.numer + self.numer * other.denom + self.denom * other.numer,
			self.denom * other.denom,
		)

	def  __or__ (self, other: Dist, /) -> Self: return ~(~self & ~other)
	def  __sub__(self, other: Dist, /) -> Self: return    self & ~other

	def  __xor__(self, other: Dist, /) -> Self: return (self @ other) - (self & other)
#	def  __xor__(self, value: Dist, /) -> Self: return (self | value) - (self & value)
#	def  __xor__(self, value: Dist, /) -> Self: return (self - value) | (value - self)

	def __ror__ (self, other: Dist, /) -> Self: return NotImplemented
	def __rand__(self, other: Dist, /) -> Self: return NotImplemented
	def __rxor__(self, other: Dist, /) -> Self: return NotImplemented

	def __invert__(self) -> Self:
		cls = type(self)

		return cls(
			self.denom,
			self.numer,
		)

	def __le__(self, other: Dist, /) -> bool: return self.numer * other.denom <= other.numer * self.denom
	def __ge__(self, other: Dist, /) -> bool: return self.numer * other.denom >= other.numer * self.denom
	def __eq__(self, other: Dist, /) -> bool:
		return self <= other and self >= other

	def __ne__(self, other: Dist, /) -> bool: return                   not self == other
	def __lt__(self, other: Dist, /) -> bool: return self <= other and not self == other
	def __gt__(self, other: Dist, /) -> bool: return self >= other and not self == other


	@classmethod
	def min(cls) -> Self:
		return cls(
			0,
			1,
		)

	@classmethod
	def max(cls) -> Self:
		return cls(
			1,
			0,
		)


class Bool(Dist):

	__slots__ = ()

	def __new__(cls,
		numer: int = 0,
		denom: int = 1, /
	) -> Self:
		if numer and denom:
			raise ValueError

		return super().__new__(cls,
			numer,
			denom,
		)

	def __bool__(self) -> bool:
		return bool(self.denom)


class Prob(Dist):

	__slots__ = ()


	def __mul__(self, other: Dist, /) -> Self:
		cls = type(self)

		numer = self.numer * other.numer
		denom = self.denom * other.denom

		return cls.mid() if numer == denom == 0 else cls(
			numer,
			denom,
		)


	@classmethod
	def mid(cls) -> Self:
		return cls(
			1,
			1,
		)
