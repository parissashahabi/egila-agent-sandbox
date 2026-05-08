"""
Unit tests for src/data_structures.py  (Stack and Queue)
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.data_structures import Stack, Queue


# ─────────────────────────────────────────────────────────────────────────────
# Stack tests
# ─────────────────────────────────────────────────────────────────────────────

class TestStackInitialState(unittest.TestCase):
    def setUp(self):
        self.stack = Stack()

    def test_new_stack_is_empty(self):
        self.assertTrue(self.stack.is_empty())

    def test_new_stack_size_is_zero(self):
        self.assertEqual(self.stack.size(), 0)


class TestStackPush(unittest.TestCase):
    def setUp(self):
        self.stack = Stack()

    def test_push_single_item_makes_stack_non_empty(self):
        self.stack.push(1)
        self.assertFalse(self.stack.is_empty())

    def test_push_increases_size(self):
        self.stack.push("a")
        self.stack.push("b")
        self.assertEqual(self.stack.size(), 2)

    def test_push_various_types(self):
        self.stack.push(42)
        self.stack.push("hello")
        self.stack.push([1, 2, 3])
        self.assertEqual(self.stack.size(), 3)


class TestStackPop(unittest.TestCase):
    def setUp(self):
        self.stack = Stack()

    def test_pop_returns_last_pushed_item(self):
        self.stack.push(10)
        self.stack.push(20)
        self.assertEqual(self.stack.pop(), 20)

    def test_pop_lifo_order(self):
        for i in range(1, 4):
            self.stack.push(i)
        self.assertEqual(self.stack.pop(), 3)
        self.assertEqual(self.stack.pop(), 2)
        self.assertEqual(self.stack.pop(), 1)

    def test_pop_decreases_size(self):
        self.stack.push(1)
        self.stack.push(2)
        self.stack.pop()
        self.assertEqual(self.stack.size(), 1)

    def test_pop_until_empty(self):
        self.stack.push("only")
        self.stack.pop()
        self.assertTrue(self.stack.is_empty())

    # ── error conditions ─────────────────────────────────────────────────────
    def test_pop_from_empty_raises_index_error(self):
        with self.assertRaises(IndexError):
            self.stack.pop()


class TestStackPeek(unittest.TestCase):
    def setUp(self):
        self.stack = Stack()

    def test_peek_returns_top_item(self):
        self.stack.push(1)
        self.stack.push(2)
        self.assertEqual(self.stack.peek(), 2)

    def test_peek_does_not_remove_item(self):
        self.stack.push(99)
        self.stack.peek()
        self.assertEqual(self.stack.size(), 1)

    def test_peek_after_push_and_pop(self):
        self.stack.push(1)
        self.stack.push(2)
        self.stack.pop()
        self.assertEqual(self.stack.peek(), 1)

    # ── error conditions ─────────────────────────────────────────────────────
    def test_peek_at_empty_raises_index_error(self):
        with self.assertRaises(IndexError):
            self.stack.peek()


class TestStackMixed(unittest.TestCase):
    """Integration-style tests mixing multiple Stack operations."""

    def test_push_pop_push_pop(self):
        stack = Stack()
        stack.push("a")
        stack.pop()
        stack.push("b")
        self.assertEqual(stack.pop(), "b")
        self.assertTrue(stack.is_empty())

    def test_size_tracks_correctly(self):
        stack = Stack()
        for i in range(5):
            stack.push(i)
        for _ in range(3):
            stack.pop()
        self.assertEqual(stack.size(), 2)


# ─────────────────────────────────────────────────────────────────────────────
# Queue tests
# ─────────────────────────────────────────────────────────────────────────────

class TestQueueInitialState(unittest.TestCase):
    def setUp(self):
        self.queue = Queue()

    def test_new_queue_is_empty(self):
        self.assertTrue(self.queue.is_empty())

    def test_new_queue_size_is_zero(self):
        self.assertEqual(self.queue.size(), 0)


class TestQueueEnqueue(unittest.TestCase):
    def setUp(self):
        self.queue = Queue()

    def test_enqueue_single_item_makes_queue_non_empty(self):
        self.queue.enqueue(1)
        self.assertFalse(self.queue.is_empty())

    def test_enqueue_increases_size(self):
        self.queue.enqueue("x")
        self.queue.enqueue("y")
        self.assertEqual(self.queue.size(), 2)

    def test_enqueue_various_types(self):
        self.queue.enqueue(None)
        self.queue.enqueue({"key": "value"})
        self.assertEqual(self.queue.size(), 2)


class TestQueueDequeue(unittest.TestCase):
    def setUp(self):
        self.queue = Queue()

    def test_dequeue_returns_first_enqueued_item(self):
        self.queue.enqueue(10)
        self.queue.enqueue(20)
        self.assertEqual(self.queue.dequeue(), 10)

    def test_dequeue_fifo_order(self):
        for i in range(1, 4):
            self.queue.enqueue(i)
        self.assertEqual(self.queue.dequeue(), 1)
        self.assertEqual(self.queue.dequeue(), 2)
        self.assertEqual(self.queue.dequeue(), 3)

    def test_dequeue_decreases_size(self):
        self.queue.enqueue(1)
        self.queue.enqueue(2)
        self.queue.dequeue()
        self.assertEqual(self.queue.size(), 1)

    def test_dequeue_until_empty(self):
        self.queue.enqueue("only")
        self.queue.dequeue()
        self.assertTrue(self.queue.is_empty())

    # ── error conditions ─────────────────────────────────────────────────────
    def test_dequeue_from_empty_raises_index_error(self):
        with self.assertRaises(IndexError):
            self.queue.dequeue()


class TestQueuePeek(unittest.TestCase):
    def setUp(self):
        self.queue = Queue()

    def test_peek_returns_front_item(self):
        self.queue.enqueue("first")
        self.queue.enqueue("second")
        self.assertEqual(self.queue.peek(), "first")

    def test_peek_does_not_remove_item(self):
        self.queue.enqueue(42)
        self.queue.peek()
        self.assertEqual(self.queue.size(), 1)

    def test_peek_after_dequeue(self):
        self.queue.enqueue(1)
        self.queue.enqueue(2)
        self.queue.dequeue()
        self.assertEqual(self.queue.peek(), 2)

    # ── error conditions ─────────────────────────────────────────────────────
    def test_peek_at_empty_raises_index_error(self):
        with self.assertRaises(IndexError):
            self.queue.peek()


class TestQueueMixed(unittest.TestCase):
    """Integration-style tests mixing multiple Queue operations."""

    def test_enqueue_dequeue_enqueue_dequeue(self):
        queue = Queue()
        queue.enqueue("a")
        queue.dequeue()
        queue.enqueue("b")
        self.assertEqual(queue.dequeue(), "b")
        self.assertTrue(queue.is_empty())

    def test_size_tracks_correctly(self):
        queue = Queue()
        for i in range(5):
            queue.enqueue(i)
        for _ in range(3):
            queue.dequeue()
        self.assertEqual(queue.size(), 2)

    def test_fifo_ordering_preserved_after_mixed_operations(self):
        queue = Queue()
        queue.enqueue("a")
        queue.enqueue("b")
        queue.dequeue()         # removes "a"
        queue.enqueue("c")
        self.assertEqual(queue.dequeue(), "b")
        self.assertEqual(queue.dequeue(), "c")


if __name__ == "__main__":
    unittest.main()
