from collections import deque


def breadth_first_search(graph, start):
    visited = {start}
    queue = deque([start])
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbor in graph[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return order


graph = {"A": ["B", "C"], "B": ["D"], "C": [], "D": []}
assert breadth_first_search(graph, "A") == ["A", "B", "C", "D"]
# Time: O(V + E); space: O(V), assuming adjacency-list representation.


# Additional examples: stacks, monotonic stacks, DFS, heaps, Dijkstra, and union-find.

from heapq import heappop, heappush
from typing import TypeVar

T = TypeVar("T")


def next_greater_values(values: list[int]) -> list[int | None]:
    """Return the next greater value to the right for each position."""
    result: list[int | None] = [None] * len(values)
    pending: list[int] = []
    for index, value in enumerate(values):
        while pending and values[pending[-1]] < value:
            previous = pending.pop()
            result[previous] = value
        pending.append(index)
    return result


assert next_greater_values([2, 1, 3, 2, 4]) == [3, 3, 4, 4, None]
assert next_greater_values([]) == []


def depth_first_search(graph: dict[str, list[str]], start: str) -> list[str]:
    """Iterative DFS; preserves adjacency order in the resulting traversal."""
    visited: set[str] = set()
    stack = [start]
    order: list[str] = []
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        order.append(node)
        stack.extend(reversed(graph.get(node, [])))
    return order


dfs_graph = {"A": ["B", "C"], "B": ["D"], "C": [], "D": []}
assert depth_first_search(dfs_graph, "A") == ["A", "B", "D", "C"]


def dijkstra(
    graph: dict[str, list[tuple[str, int]]], start: str
) -> dict[str, int]:
    """Shortest distances from start for a graph with non-negative weights."""
    distances = {start: 0}
    frontier: list[tuple[int, str]] = [(0, start)]
    while frontier:
        distance, node = heappop(frontier)
        if distance != distances[node]:
            continue  # Ignore an outdated heap entry.
        for neighbor, weight in graph.get(node, []):
            if weight < 0:
                raise ValueError("Dijkstra requires non-negative edge weights")
            candidate = distance + weight
            if candidate < distances.get(neighbor, float("inf")):
                distances[neighbor] = candidate
                heappush(frontier, (candidate, neighbor))
    return distances


weighted_graph = {
    "A": [("B", 4), ("C", 1)],
    "B": [("D", 1)],
    "C": [("B", 2), ("D", 5)],
    "D": [],
}
assert dijkstra(weighted_graph, "A") == {"A": 0, "C": 1, "B": 3, "D": 4}
assert dijkstra({"A": [], "Z": []}, "A") == {"A": 0}


class DisjointSet:
    """Disjoint-set union with path compression and union by size."""

    def __init__(self, size: int) -> None:
        if size < 0:
            raise ValueError("size must be non-negative")
        self.parent = list(range(size))
        self.component_size = [1] * size

    def find(self, item: int) -> int:
        if not 0 <= item < len(self.parent):
            raise IndexError(item)
        if self.parent[item] != item:
            self.parent[item] = self.find(self.parent[item])
        return self.parent[item]

    def union(self, left: int, right: int) -> bool:
        left_root = self.find(left)
        right_root = self.find(right)
        if left_root == right_root:
            return False
        if self.component_size[left_root] < self.component_size[right_root]:
            left_root, right_root = right_root, left_root
        self.parent[right_root] = left_root
        self.component_size[left_root] += self.component_size[right_root]
        return True

    def connected(self, left: int, right: int) -> bool:
        return self.find(left) == self.find(right)


groups = DisjointSet(5)
assert groups.union(0, 1)
assert groups.union(1, 2)
assert groups.connected(0, 2)
assert not groups.connected(0, 4)
assert not groups.union(0, 2)
try:
    groups.find(5)
except IndexError:
    pass
else:
    raise AssertionError("out-of-range item should fail")


# Hashing contract: equal keys must have equal hashes.
class ImmutableUserKey:
    def __init__(self, user_id: int) -> None:
        self.user_id = user_id

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ImmutableUserKey):
            return NotImplemented
        return self.user_id == other.user_id

    def __hash__(self) -> int:
        return hash(self.user_id)


assert ImmutableUserKey(9) == ImmutableUserKey(9)
assert hash(ImmutableUserKey(9)) == hash(ImmutableUserKey(9))
