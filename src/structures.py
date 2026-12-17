"""Hand-written structures: hash table (chaining) and linked queue."""


class HashTable:
    def __init__(self, size=101):
        self.buckets = [[] for _ in range(size)]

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

    def delete(self, key):
        bucket = self._bucket(key)
        for i in range(len(bucket)):
            if bucket[i][0] == key:
                bucket.pop(i)
                return True
        return False


class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedQueue:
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

    def front(self):
        return None if self.head is None else self.head.value

    def remove(self, value):
        previous, node = None, self.head
        while node is not None:
            if node.value == value:
                if previous is None:
                    self.head = node.next
                else:
                    previous.next = node.next
                if node is self.tail:
                    self.tail = previous
                self.size -= 1
                return True
            previous, node = node, node.next
        return False

    def dequeue(self):
        value = self.front()
        if value is not None:
            self.remove(value)
        return value
