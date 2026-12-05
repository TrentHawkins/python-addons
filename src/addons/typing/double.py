import abc

from .single.addition import AddGroup, AddMonoid
from .single.multiplication import MulMonoid, MulCommutative, MulDivision


class Bimonoid(AddMonoid, MulMonoid, abc.ABC):

	...


class Semiring(Bimonoid, abc.ABC):

	...


class Ring(AddGroup, Semiring, abc.ABC):

	...


class CommutativeRing(Ring, MulCommutative, abc.ABC):

	...


class DivisionRing(Ring, MulDivision, abc.ABC):

	...


class Field(CommutativeRing, DivisionRing, abc.ABC):

	...
