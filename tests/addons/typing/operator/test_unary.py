import typing

from addons.typing.operator.unary import Inversion, Negation


class TestNegation:

	def test_requires_only_negation(self):
		assert Negation.__abstractmethods__ == frozenset({"__neg__"})


class TestInversion:

	class Conjugate(Inversion):

		def __init__(self, value: complex):
			self.value = value

		def __invert__(self, /) -> typing.Self:
			return type(self)(self.value.conjugate())

	def test_requires_only_inversion(self):
		assert Inversion.__abstractmethods__ == frozenset({"__invert__"})

	def test_inversion_hook_can_model_conjugation(self):
		value = self.Conjugate(2 + 3j)

		assert (~value).value == 2 - 3j
		assert (~~value).value == value.value
