import abc

from .single.addition import AddGroup
from .single.multiplication import MulMonoid, MulCommutative, MulDivision


class Ring(AddGroup, MulMonoid, abc.ABC):

	...


class CommutativeRing(Ring, MulCommutative, abc.ABC):

	...


class DivisionRing(Ring, MulDivision, abc.ABC):

	...


class Field(CommutativeRing, DivisionRing, abc.ABC):

	...
