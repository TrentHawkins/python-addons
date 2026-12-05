from addons.typing.operator.nullary import Zero, Half, Full


class TestZero:

	def test_does_not_require_addition(self):
		assert Zero.__abstractmethods__ == frozenset({"min"})


class TestHalf:

	def test_does_not_require_multiplication(self):
		assert Half.__abstractmethods__ == frozenset({"mid"})


class TestFull:

	def test_does_not_require_parallel_addition(self):
		assert Full.__abstractmethods__ == frozenset({"max"})
