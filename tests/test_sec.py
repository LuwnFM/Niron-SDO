"""Independent SEC semantic oracle tests."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))
from sec_reference import Node, conditional_proof, evaluate, guarded_evaluate, normalized, plan

X = ("var", "x", 0)
Y = ("var", "x", 1)
C = lambda n: ("const", n)


class SEC(unittest.TestCase):
    def test_user_example(self):
        nodes = [Node(str(i), C(v), 2, i, 5) for i, v in enumerate([1, 2, 1, 2, 2])]
        result = plan(nodes, 2)
        self.assertEqual(len(set(result["aliases"].values())), 2)
        self.assertEqual(result["after_peak"], 2)
        self.assertEqual(result["after_work"], 0)
        self.assertEqual(set(result["markers"].values()), {"R0"})

    def test_modular_equivalence(self):
        expressions = [("mul", X, C(2)), ("add", X, X), ("shl", X, C(1))]
        nodes = [Node(str(i), e, 8, 0, 3, cost=c)
                 for i, (e, c) in enumerate(zip(expressions, [3, 2, 1]))]
        result = plan(nodes, 1)
        self.assertEqual(set(result["aliases"].values()), {"2"})
        self.assertEqual(result["before_work"], 6)
        self.assertEqual(result["after_work"], 1)
        for x in range(256):
            self.assertEqual(len({evaluate(e, 8, {("x", 0): x}) for e in expressions}), 1)

    def test_epochs_gates_effects_gradients_and_exclusive(self):
        nodes = [
            Node("a", X, 8, 0, 3),
            Node("epoch", Y, 8, 0, 3),
            Node("gate", X, 8, 0, 3, requires=frozenset({"dma_done"})),
            Node("effect", X, 8, 0, 3, pure=False),
            Node("mutable", X, 8, 0, 3, immutable=False),
            Node("gradient", X, 8, 0, 3, gradient=True),
            Node("wide", X, 16, 0, 3),
        ]
        p = plan(nodes, 8, [("a", "epoch")])
        self.assertEqual(p["aliases"], {n.name: n.name for n in nodes})
        self.assertEqual(p["hypotheses"], (("a", "epoch", "R3"),))
        self.assertEqual(p["gates"]["gate"], frozenset({"dma_done"}))

    def test_lifetime_growth_rejected(self):
        nodes = [Node("a", X, 8, 0, 0), Node("b", C(4), 8, 1, 1),
                 Node("c", X, 8, 2, 2)]
        p = plan(nodes, 1)
        self.assertEqual(p["aliases"]["c"], "c")
        self.assertEqual(p["after_peak"], 1)
        self.assertEqual(plan(nodes, 2)["aliases"]["c"], "a")

    def test_budget_failure(self):
        with self.assertRaises(ValueError):
            plan([Node("a", X, 8, 0, 1), Node("b", Y, 8, 0, 1)], 1)

    def test_conditional_and_fallback(self):
        a = Node("a", ("mul", X, X), 8, 0, 1, cost=2)
        b = Node("b", ("mul", X, C(2)), 8, 0, 1)
        guard = {("x", 0): (0, 2)}
        self.assertEqual(conditional_proof(a, b, guard), "R2")
        self.assertEqual(guarded_evaluate(a, b, guard, {("x", 0): 2}), (4, 4, 1))
        self.assertEqual(guarded_evaluate(a, b, guard, {("x", 0): 3}), (9, 6, 2))
        self.assertEqual(conditional_proof(a, b, {("x", 0): (0, 3)}), "R3")

    def test_guard_snapshot_and_types(self):
        a = Node("a", ("mul", X, X), 8, 0, 1)
        b = Node("b", ("mul", X, C(2)), 8, 0, 1)
        for domain in ([0, False], [0, "2"], iter([0, 2]), [0, 2] * 2049):
            guard = {("x", 0): domain}
            self.assertEqual(conditional_proof(a, b, guard), "R3")
        self.assertEqual(guarded_evaluate(a, b, {("x", 0): [0, False]}, {("x", 0): 3}), (9, 6, 2))
        self.assertEqual(guarded_evaluate(a, b, {("x", 0): [0, 2]}, {("x", 0): 2}), (4, 4, 1))

    def test_proof_limit(self):
        a = Node("a", ("add", X, Y), 64, 0, 1)
        b = Node("b", X, 64, 0, 1)
        self.assertEqual(conditional_proof(a, b, {("x", 0): (0,)}), "R3")

    def test_invalid_shift(self):
        for count in [-1, 8, 256]:
            with self.assertRaises(ValueError):
                normalized(("shl", X, C(count)), 8)

    def test_const_modular_and_distinct(self):
        self.assertEqual(normalized(C(257), 8), normalized(C(1), 8))
        self.assertNotEqual(normalized(X, 8), normalized(Y, 8))


if __name__ == "__main__":
    unittest.main()
