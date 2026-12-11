# test_task7.py  -  run with: python -m unittest test_task7 -v
import unittest
from task7_poisoned_wine import *


class TestTask7(unittest.TestCase):
    def setUp(self):
        self.k = testersNeeded(N)
        self.actions = [[None] * self.k for _ in range(N)]
        assignActions(0, N, 0, self.k, self.actions)

    def test_testersNeeded(self):
        self.assertEqual(testersNeeded(1000), 4)

    def test_decodeResults(self):
        self.assertEqual(decodeResults([33, None, 30, 32], 4), 830)

    def test_assignActions(self):
        self.assertEqual(self.actions[487], [2, 1, 3, 1])
        self.assertEqual(len({tuple(r) for r in self.actions}), N)   # all labels unique

    def test_buildSchedule(self):
        schedule = buildSchedule(self.actions, 10, self.k)
        self.assertIn(487, schedule[6][2])

    def test_simulateTests(self):
        schedule = buildSchedule(self.actions, 10, self.k)
        self.assertEqual(simulateTests(schedule, 487), [None] * 6 + [32, 31, 33, 31])

    def test_designWineTests(self):
        self.assertEqual(designWineTests(3), (False, None, None))
        _, schedule, decoder = designWineTests(8)
        for testers in (10, 8, 4):
            _, schedule, decoder = designWineTests(testers)
            self.assertTrue(all(decoder(simulateTests(schedule, b)) == b for b in range(N)))

if __name__ == "__main__":
    unittest.main()