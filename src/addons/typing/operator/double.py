import abc

from .single import AddGroup, MulMonoid, MulCommutative, MulDivision


class Ring(AddGroup, MulMonoid, abc.ABC):

	"""An abelian additive group and a multiplicative monoid, with both distributive laws."""


class CommutativeRing(Ring, MulCommutative, abc.ABC):

	...


class DivisionRing(Ring, MulDivision, abc.ABC):

	...


class Field(CommutativeRing, DivisionRing, abc.ABC):

	...
