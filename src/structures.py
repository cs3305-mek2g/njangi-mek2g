"""Hand-written structures. Python lists are used only as arrays."""


class HashTable:
    """Separate chaining. Invariant: a key is in exactly one bucket, once."""

    def __init__(self, size=11):
        self.buckets = [[] for _ in range(size)]
        self.count = 0

    def _bucket(self, key):
        h = 0
        for ch in key:
            h = (h * 31 + ord(ch)) % len(self.buckets)
        return self.buckets[h]

    def get(self, key):
        for k, value in self._bucket(key):
            if k == key:
                return value
        return None

    def put(self, key, value):
        bucket = self._bucket(key)
        for i in range(len(bucket)):
            if bucket[i][0] == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self.count += 1
        if self.count * 4 > len(self.buckets) * 3:  # load factor > 0.75
            self._resize()

    def _resize(self):
        old = self.buckets
        self.buckets = [[] for _ in range(len(old) * 2 + 1)]
        for bucket in old:
            for key, value in bucket:
                self._bucket(key).append((key, value))

    def delete(self, key):
        bucket = self._bucket(key)
        for i in range(len(bucket)):
            if bucket[i][0] == key:
                bucket.pop(i)
                self.count -= 1
                return True
        return False

    def values(self):
        for bucket in self.buckets:
            for _, value in bucket:
                yield value


class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedQueue:
    """Invariant: head is next to be served; tail.next is None."""

    def __init__(self):
        self.head = self.tail = None
        self.size = 0

    def enqueue(self, value):
        node = Node(value)
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self.size += 1

    def peek(self):
        return None if self.head is None else self.head.value

    def _find(self, value):
        previous, node = None, self.head
        while node is not None and node.value != value:
            previous, node = node, node.next
        return previous, node

    def remove(self, value):
        previous, node = self._find(value)
        if node is None:
            return False
        if previous is None:
            self.head = node.next
        else:
            previous.next = node.next
        if node is self.tail:
            self.tail = previous
        self.size -= 1
        return True

    def dequeue(self):
        value = self.peek()
        if value is not None:
            self.remove(value)
        return value

    def swap(self, a, b):
        """Exchange two values; the links do not change."""
        first, second = self._find(a)[1], self._find(b)[1]
        if first is None or second is None:
            raise ValueError("both members must still be waiting")
        first.value, second.value = b, a

    def to_list(self):
        result, node = [], self.head
        while node is not None:
            result.append(node.value)
            node = node.next
        return result
