from addons.typing.operator.nullary import AddIdentity, MulIdentity


class TestAddIdentity:

	def test_does_not_require_addition(self):
		assert AddIdentity.__abstractmethods__ == frozenset({"min"})


class TestMulIdentity:

	def test_does_not_require_multiplication(self):
		assert MulIdentity.__abstractmethods__ == frozenset({"mid"})
