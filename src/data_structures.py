"""
Simple data-structure helpers: a Stack and a Queue.
"""


class Stack:
    """Last-In First-Out (LIFO) stack."""

    def __init__(self):
        self._items = []

    def push(self, item):
        """Push item onto the top of the stack."""
        self._items.append(item)

    def pop(self):
        """
        Remove and return the top item.

        Raises:
            IndexError: if the stack is empty.
        """
        if self.is_empty():
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self):
        """
        Return the top item without removing it.

        Raises:
            IndexError: if the stack is empty.
        """
        if self.is_empty():
            raise IndexError("peek at empty stack")
        return self._items[-1]

    def is_empty(self):
        """Return True if the stack has no items."""
        return len(self._items) == 0

    def size(self):
        """Return the number of items in the stack."""
        return len(self._items)


class Queue:
    """First-In First-Out (FIFO) queue."""

    def __init__(self):
        self._items = []

    def enqueue(self, item):
        """Add item to the back of the queue."""
        self._items.append(item)

    def dequeue(self):
        """
        Remove and return the front item.

        Raises:
            IndexError: if the queue is empty.
        """
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        return self._items.pop(0)

    def peek(self):
        """
        Return the front item without removing it.

        Raises:
            IndexError: if the queue is empty.
        """
        if self.is_empty():
            raise IndexError("peek at empty queue")
        return self._items[0]

    def is_empty(self):
        """Return True if the queue has no items."""
        return len(self._items) == 0

    def size(self):
        """Return the number of items in the queue."""
        return len(self._items)
