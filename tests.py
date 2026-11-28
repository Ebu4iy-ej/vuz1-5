"""
tests.py — проверка всех алгоритмов: примеры из заданий + сравнение с «тупыми» решениями на случайных данных.
Запуск:  python tests.py
"""
import random
import unittest

from task1_sorting import bubble_sort, merge_sort, quick_sort, run
from task2_strings import cyclic_shift, find_all, kmp_steps
from task3_stack import bracket_steps, min_removals, nearest_smaller
from task4_tree import build_tree, is_balanced, parse_sequence, single_child_nodes
from task5_graphs import (best_site, dijkstra, floyd_steps, parse_school, parse_trucks,
                          solve_trucks, INF)


class TestSorting(unittest.TestCase):
    def test_random_arrays(self):
        for algorithm in (bubble_sort, merge_sort, quick_sort):          # каждая сортировка
            for _ in range(200):
                data = [random.randint(-20, 20) for _ in range(random.randint(0, 30))]  # с повторами
                copy = list(data)
                run(algorithm(copy))                                     # сортируем копию
                self.assertEqual(copy, sorted(data), algorithm.__name__)


class TestStrings(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(find_all("ababbababa", "aba"), [0, 5, 7])
        self.assertEqual(cyclic_shift("a", "b"), -1)
        self.assertEqual(cyclic_shift("zabcd", "abcdz"), 4)

    def test_random(self):
        for _ in range(500):
            s = "".join(random.choice("ab") for _ in range(random.randint(1, 12)))
            t = "".join(random.choice("ab") for _ in range(random.randint(1, 4)))
            naive = [i for i in range(len(s) - len(t) + 1) if s[i:i + len(t)] == t]
            self.assertEqual(find_all(s, t), naive)
            self.assertEqual([i - k + 1 for kind, i, k in kmp_steps(s, t) if kind == "found"], naive)
            u = "".join(random.choice("ab") for _ in range(len(s)))
            brute = next((k for k in range(len(s)) if (s[len(s) - k:] + s[:len(s) - k] if k else s) == u), -1)
            self.assertEqual(cyclic_shift(s, u), brute)


class TestStack(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(min_removals("())(()"), 2)
        self.assertEqual(nearest_smaller([1, 2, 3, 2, 1, 4, 2, 5, 3, 1]), [-1, 4, 3, 4, -1, 6, 9, 8, 9, -1])

    def test_random(self):
        for _ in range(500):
            s = "".join(random.choice("()") for _ in range(random.randint(0, 14)))
            last = list(bracket_steps(s))[-1]
            self.assertEqual(len(last["bad"]) + len(last["stack"]), min_removals(s))
            a = [random.randint(0, 6) for _ in range(random.randint(1, 12))]
            brute = [next((j for j in range(i + 1, len(a)) if a[j] < a[i]), -1) for i in range(len(a))]
            self.assertEqual(nearest_smaller(a), brute)


class TestTree(unittest.TestCase):
    def test_examples(self):
        root = build_tree(parse_sequence("7 3 2 1 9 5 4 6 8 0"))
        self.assertEqual(single_child_nodes(root), [2, 9])
        self.assertTrue(is_balanced(root))
        self.assertFalse(is_balanced(build_tree([1, 2, 3])))             # цепочка — не сбалансирована

    def test_deep_chain_has_no_recursion_error(self):
        root = build_tree(list(range(1, 3001)))                          # дерево-«палка» из 3000 вершин
        self.assertEqual(len(single_child_nodes(root)), 2999)
        self.assertFalse(is_balanced(root))


class TestGraphs(unittest.TestCase):
    def test_examples(self):
        n, capital, cities, adj, _ = parse_trucks("5 4 5 1\n1 2 3 4 5\n1 2 1\n2 3 10\n3 4 100\n4 5 100\n")
        self.assertEqual(solve_trucks(n, capital, cities, adj), [(1, 0), (2, 1), (3, 11), (4, 111), (5, 211)])
        n, edges = parse_school("3 2\n1 2 1\n2 3 2\n")
        self.assertEqual(best_site(n, edges)[0], 2)
        self.assertEqual(best_site(1, [])[0], 1)                         # одна площадка, дорог нет

    def test_floyd_matches_dijkstra(self):
        for _ in range(100):
            n = random.randint(2, 9)
            edges = [(random.randint(1, n), random.randint(1, n), random.randint(0, 9))
                     for _ in range(random.randint(0, 15))]
            adj = [[] for _ in range(n + 1)]
            for u, v, w in edges:
                adj[u].append((v, w))
                adj[v].append((u, w))
            dist = None
            for state in floyd_steps(n, edges):
                dist = state["dist"]
            for v in range(1, n + 1):
                self.assertEqual(dist[v][1:], dijkstra(n, adj, v)[1:])


if __name__ == "__main__":
    unittest.main(verbosity=2)
