from addons.typing.operator.binary import Difference, Division


class TestDifference:

	def test_requires_only_subtraction(self):
		assert Difference.__abstractmethods__ == frozenset({"__sub__"})


class TestDivision:

	def test_requires_only_division(self):
		assert Division.__abstractmethods__ == frozenset({"__truediv__"})
