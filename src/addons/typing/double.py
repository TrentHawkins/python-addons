import abc

from .single.addition import AddGroup, AddMonoid
from .single.multiplication import MulMonoid, MulCommutative, MulDivision


class StrongBiMonoid(AddMonoid, MulMonoid, abc.ABC):

	...


class SemiRing(StrongBiMonoid, abc.ABC):

	...


class Ring(AddGroup, SemiRing, abc.ABC):

	...


class CommutativeRing(Ring, MulCommutative, abc.ABC):

	...


class DivisionRing(Ring, MulDivision, abc.ABC):

	...


class Field(CommutativeRing, DivisionRing, abc.ABC):

	...
