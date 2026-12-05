from addons.typing.operator.unary import Inversion, Negation


class TestInversion:

	def test_requires_only_inversion(self):
		assert Inversion.__abstractmethods__ == frozenset({"__invert__"})


class TestNegation:

	def test_requires_only_negation(self):
		assert Negation.__abstractmethods__ == frozenset({"__neg__"})
