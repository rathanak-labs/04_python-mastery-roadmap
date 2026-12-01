# Chapter 13 — Data Structures & Algorithms

**Level:** Intermediate to advanced · **Prerequisites:** Chapters 01–12 · **Python:** 3.11+

## Learning outcomes
Choose data structures based on operations, analyze time and space complexity, implement common search/sort/graph algorithms, and explain assumptions behind Big-O claims.

## 1. Why data structures matter
An algorithm is a sequence of steps that transforms input into output. A data structure determines how data is organized and which operations are efficient. The same algorithm can be fast or slow depending on the structure used.

Start by asking: which operations dominate—lookup, insertion, deletion, ordering, traversal, or range queries?

## 2. Core Python structures

| Structure | Main strengths | Typical costs |
|---|---|---|
| list | Indexed sequence, append | Index O(1); append amortized O(1); insert/delete at front O(n) |
| tuple | Fixed sequence, hashable if elements hashable | Index O(1) |
| dict | Key/value lookup | Average lookup/insert O(1), worst-case can degrade |
| set | Membership and uniqueness | Average membership O(1) |
| deque | Queue operations at both ends | Append/pop at either end O(1) |
| heap | Priority queue | Peek O(1); push/pop O(log n) |

These are typical implementation costs, not universal guarantees for every input or implementation. A Python list is a dynamic array of object references. A dict/set is a hash table. collections.deque is designed for efficient operations at both ends.

## 3. Choose by workload
If you repeatedly ask whether an item is present, a set is often better than a list. If you need a FIFO queue, use deque rather than list.pop(0), which shifts the remaining elements. If you repeatedly need the smallest-priority task, use heapq.

~~~python
from collections import deque
from heapq import heappush, heappop

queue = deque(["first", "second"])
assert queue.popleft() == "first"

tasks = []
heappush(tasks, (2, "normal"))
heappush(tasks, (1, "urgent"))
assert heappop(tasks) == (1, "urgent")
~~~

## 4. Searching
Linear search checks items one by one and takes O(n) time. Binary search repeatedly halves a **sorted** search space and takes O(log n) time:

~~~python
def binary_search(values, target):
    low = 0
    high = len(values) - 1

    while low <= high:
        middle = (low + high) // 2
        if values[middle] == target:
            return middle
        if values[middle] < target:
            low = middle + 1
        else:
            high = middle - 1

    return None

assert binary_search([2, 4, 6, 8, 10], 8) == 3
~~~

The sorted-input precondition is essential. If the data is not sorted, sorting first costs O(n log n), which may not be worthwhile for a single lookup.

## 5. Sorting
Comparison sorting algorithms such as merge sort and heapsort typically run in O(n log n). Python's sorted() and list.sort() use Timsort, which is stable and exploits existing ordered runs. Prefer built-in sorting unless the problem requires a specialized algorithm.

~~~python
users = [
    {"name": "Ada", "score": 90},
    {"name": "Grace", "score": 95},
]
ranked = sorted(users, key=lambda user: user["score"], reverse=True)
~~~

The key function is called to derive a comparison key. Do not write a comparator loop when a key function expresses the ordering directly.

## 6. Graphs and breadth-first search
A graph consists of vertices and edges. An adjacency list stores each vertex's neighbors. Breadth-first search explores by distance from the start and uses a queue:

~~~python
from collections import deque

def bfs(graph, start):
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
~~~

For an adjacency-list graph, BFS is O(V + E) time because each vertex is enqueued at most once and each edge is examined a bounded number of times. It uses O(V) additional space for visited and the queue. BFS finds shortest paths in an unweighted graph; weighted shortest paths require an algorithm such as Dijkstra's.

## 7. Recursion and stacks
A recursive function calls itself on a smaller subproblem. Each call consumes a frame and stores local state. Recursion is natural for tree traversal but can hit Python's recursion limit. An explicit stack can avoid deep call nesting and make memory behavior more visible.

## 8. Complexity analysis method
1. Define input size (n, V, E, etc.).
2. Count dominant operations.
3. Identify nested or repeated work.
4. State best/average/worst case if they differ.
5. Include auxiliary space, not just input storage.
6. State assumptions (hash quality, sorted input, graph representation).

Big-O suppresses constants and lower-order terms. It does not measure memory locality, interpreter overhead, database/network latency, or constant factors.

## 9. Common mistakes
- Calling dict lookup guaranteed O(1) without stating average-case assumptions.
- Using list.pop(0) for a queue.
- Applying binary search to unsorted data.
- Forgetting the visited set in graph traversal.
- Ignoring recursion depth and stack space.
- Sorting all data when only a few top results are needed.
- Claiming an algorithm is O(n) while hiding a nested scan.

## 10. Best practices and alternatives
Use built-in containers and algorithms first. Choose a structure by the operations you need, not by familiarity. For top-k results, heapq.nlargest can be useful when k is small relative to n; full sorting may be better when k is large. Benchmark real workloads after complexity analysis.

## 11. Language comparison
- **C:** arrays and pointers expose layout; Python lists hold references to objects.
- **Java:** ArrayList/HashMap/ArrayDeque correspond broadly to list/dict/deque.
- **JavaScript:** Array and Map/Set offer related roles, but runtime complexity guarantees differ.
- **PHP:** arrays are ordered maps and can serve multiple roles, with different memory/performance trade-offs.

## 12. Practice lab
1. Implement linear and binary search; test empty and boundary cases.
2. Implement a queue with deque and compare with list.pop(0).
3. Count word frequencies with a dict/Counter.
4. Implement BFS and DFS on a graph.
5. Find top-k values with heapq and compare with sorted.

**Challenge:** build a route planner for an unweighted graph, return the shortest path, analyze O(V + E) time/space, and then extend it to weighted edges using Dijkstra's algorithm.

## Interview check
- Average versus worst-case dict lookup?
- Why is list.pop(0) inefficient?
- Why does BFS find shortest unweighted paths?
- Binary search precondition and complexity?
- What is auxiliary space?

## Further reading
- [Python data structures](https://docs.python.org/3/tutorial/datastructures.html)
- [collections.deque](https://docs.python.org/3/library/collections.html#collections.deque)
- [heapq](https://docs.python.org/3/library/heapq.html)
- [Sorting HOWTO](https://docs.python.org/3/howto/sorting.html)

## 13. Line-by-line worked lab: breadth-first search

~~~python
from collections import deque

def shortest_unweighted_path(graph, start, goal):
    queue = deque([(start, [start])])
    visited = {start}
    while queue:
        node, path = queue.popleft()
        if node == goal:
            return path
        for neighbor in graph[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))
    return None
~~~

1. deque provides efficient removal from the left.
2. The queue stores the current node and path used to reach it.
3. visited prevents revisiting vertices and infinite cycling.
4. while continues until the frontier is empty.
5. popleft explores nodes in FIFO order, which gives breadth-first traversal.
6. If the current node is the goal, return its path.
7. Iterate through adjacent vertices.
8. Mark a neighbor visited when enqueuing, not when later dequeuing, so it is not queued repeatedly.
9. Append the neighbor and extended path.
10. Return None if no route exists.

For an adjacency-list graph, the underlying BFS traversal examines O(V + E) vertices and edges. However, this teaching version copies the complete path with path + [neighbor] each time it enqueues a vertex. A path can contain O(V) vertices, and up to O(V) vertices are enqueued, so path copying can raise worst-case time to O(V + E + V²) and auxiliary space to O(V²). A production version stores parent pointers and reconstructs the path once, restoring O(V + E) traversal time and O(V) auxiliary space.
## Study checkpoint

**Key takeaways**
- Choose a data structure by the operations the workload performs.
- Big-O describes growth under stated assumptions.
- Include auxiliary space and preconditions in complexity analysis.

**Flashcards**
- Q: Why use deque for FIFO? A: Efficient operations at both ends.
- Q: Binary search complexity and precondition? A: O(log n) on sorted data.
- Q: BFS complexity on adjacency lists? A: O(V + E).

**Mini quiz**
1. Why can list membership make duplicate detection O(n²)?
2. What is the difference between input space and auxiliary space?
3. Why does BFS find shortest paths in unweighted graphs?


## 14. Improved worked lab: BFS with parent pointers

The earlier teaching version stores a complete path in every queue entry. That is easy to read, but repeatedly copying `path + [neighbor]` can add substantial work and memory on long paths. A production-oriented traversal stores only each discovered node's parent and reconstructs the path once.

~~~python
from collections import deque


def shortest_path(graph, start, goal):
    queue = deque([start])
    parent = {start: None}

    while queue:
        node = queue.popleft()

        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = parent[node]
            return list(reversed(path))

        for neighbor in graph[node]:
            if neighbor not in parent:
                parent[neighbor] = node
                queue.append(neighbor)

    return None


graph = {
    "A": ["B", "C"],
    "B": ["D"],
    "C": ["D", "E"],
    "D": ["F"],
    "E": ["F"],
    "F": [],
}
assert shortest_path(graph, "A", "F") == ["A", "B", "D", "F"]
~~~

**Why this works:** BFS explores vertices in nondecreasing distance from the start. The first time a vertex is discovered, the route used to discover it is a shortest route in an unweighted graph. The `parent` dictionary records that predecessor exactly once.

**Execution snapshot**

~~~text
Start:
queue  = [A]
parent = {A: None}

After exploring A:
queue  = [B, C]
parent = {A: None, B: A, C: A}

After exploring B:
queue  = [C, D]
parent = {A: None, B: A, C: A, D: B}

When F is discovered:
parent[F] = D
~~~

Reconstruction follows `F -> D -> B -> A`, then reverses the list.

**Complexity:** traversal is O(V + E) time and O(V) auxiliary space for the queue and parent map, assuming an adjacency-list graph. Reconstructing the final path costs O(L), where L is the path length and L <= V. Total remains O(V + E).

**Assumptions:** every node used as a key is hashable, and `graph` contains an adjacency list for each expanded node. Extend the function to handle missing start/goal nodes explicitly, and test start == goal, unreachable goals, cycles, and multiple shortest paths.


## 15. Lists as dynamic arrays: references, resizing, and trade-offs

A Python list is not a linked list. In CPython, it is a resizable array of pointers to Python objects. The list owns a contiguous array of references; the objects those references point to may live elsewhere in memory.

```text
names ──► list object
           length: 3
           capacity: at least 3
           items ──► [ ref ][ ref ][ ref ][ spare ... ]
                       │      │      │
                       ▼      ▼      ▼
                     "Ada"  "Lin"  "Grace"
```

This explains several costs:

- Indexing is O(1): calculate the slot offset and read its reference.
- Appending is amortized O(1): most appends fill an unused slot; occasional growth allocates a larger pointer array and copies references.
- Inserting or deleting near the front is O(n): later references must shift.
- A shallow copy duplicates the reference array, not the referenced objects.

The exact growth factor and allocation strategy are CPython implementation details, not Python language guarantees. Do not write application logic that depends on a particular list capacity.

```python
records = [{"score": 10}, {"score": 20}]
alias = records
snapshot = records.copy()

records.append({"score": 30})
assert alias is records
assert len(snapshot) == 2

records[0]["score"] = 99
assert snapshot[0]["score"] == 99  # both lists refer to the same dict
```

**Execution reasoning:** assignment binds `alias` to the same list object. `copy()` creates a new outer list, but its elements are the original dictionary objects. A deep copy recursively copies nested objects according to the copy protocol; it is not automatically the right solution for every object graph.

## 16. Hash tables: equality, hashing, collisions, and invariants

A dictionary or set uses a hash table. Conceptually, Python computes a hash from a key, uses it to find candidate storage locations, then checks equality to determine whether a stored key matches. A hash is not a unique identifier: collisions are possible and must be resolved.

The key invariant is:

```python
a == b  implies  hash(a) == hash(b)
```

The reverse is not required. Two unequal objects may have the same hash.

Dictionary and set lookup is average-case O(1) under ordinary hash-distribution assumptions, but worst-case behavior can degrade. Hash randomization and collision-handling details are implementation/security concerns; do not assume that every lookup has a strict constant-time bound.

A key must remain hash-stable while it is stored. This is why mutable built-in containers such as list and dict are unhashable. A custom class that implements equality should carefully define hashing too; mutable value-based keys are particularly dangerous.

```python
class UserKey:
    def __init__(self, user_id: int) -> None:
        self.user_id = user_id

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, UserKey):
            return NotImplemented
        return self.user_id == other.user_id

    def __hash__(self) -> int:
        return hash(self.user_id)


users = {UserKey(7): "Ada"}
assert users[UserKey(7)] == "Ada"
```

**Important:** this class is safe only while `user_id` does not change after the key is inserted. In production, prefer immutable key state (for example, a frozen dataclass) or a stable primitive identifier.

## 17. Amortized analysis: why occasional expensive work can still be cheap

Worst-case cost for one operation and average cost across a sequence answer different questions. Amortized analysis bounds the total cost of a sequence, even if an occasional operation is expensive.

For dynamic-array append, most operations write one reference. When capacity is exhausted, a resize copies existing references. If capacity grows geometrically, the total number of copied references over n appends is O(n), so the amortized append cost is O(1).

```text
append costs (illustrative, not exact CPython capacities):
1, 1, 1, 4, 1, 1, 8, 1, 1, 1, ...
             ^           ^
        occasional resize/copy

Total cost for n appends: O(n)
Amortized cost per append: O(1)
```

Amortized O(1) does not mean every append takes the same time. It means the total work over a sequence scales linearly under the growth strategy.

## 18. Stacks, queues, and monotonic patterns

A stack is last-in, first-out (LIFO). A queue is first-in, first-out (FIFO). Python lists work well as stacks with `append()` and `pop()`; use `collections.deque` for queues that remove from the left.

```python
stack = []
stack.append("open")
stack.append("parse")
assert stack.pop() == "parse"

from collections import deque
queue = deque(["first", "second"])
assert queue.popleft() == "first"
```

A monotonic stack keeps values in increasing or decreasing order. It is useful for next-greater-element, histogram, and span problems. Each item is pushed and popped at most once, so these algorithms are often O(n), even though they contain a while loop inside a for loop.

**Reasoning pattern:** do not judge complexity by counting nested loops alone. Count how many times each item can enter and leave the data structure.

## 19. Heaps and priority queues

A binary heap is a complete binary tree usually stored in an array. In a min-heap, each parent is no greater than its children. The smallest item is at index 0.

For a zero-based array, the children of index i are at 2i + 1 and 2i + 2. The parent of a non-root node i is (i - 1) // 2. `heapq` implements a min-heap:

- `heap[0]`: O(1) smallest item.
- `heappush`: O(log n).
- `heappop`: O(log n).
- `heapify`: O(n), not O(n log n).

```python
import heapq

priorities = [(3, "later"), (1, "urgent"), (2, "soon")]
heapq.heapify(priorities)
assert heapq.heappop(priorities) == (1, "urgent")
```

Tuple priorities are compared lexicographically. If two priorities tie, Python compares the next tuple field; if those payloads are not orderable, add a monotonically increasing tie-breaker such as a task sequence number.

Use a heap when you repeatedly need the next minimum/maximum, not when you need arbitrary indexed access or a fully sorted sequence.

## 20. Sorting: stability, keys, and choosing the right tool

Python's sort is stable: records with equal keys retain their original relative order. Stability lets you sort by multiple fields in successive passes, starting with the least significant key.

```python
people = [
    ("Ada", "engineering", 2),
    ("Lin", "design", 1),
    ("Grace", "engineering", 1),
]
by_team_then_level = sorted(people, key=lambda row: row[2])
by_team_then_level = sorted(by_team_then_level, key=lambda row: row[1])
assert by_team_then_level == [
    ("Grace", "engineering", 1),
    ("Ada", "engineering", 2),
    ("Lin", "design", 1),
]
```

In practice, a single tuple key is often clearer:

```python
ranked = sorted(people, key=lambda row: (row[1], row[2]))
```

CPython uses Timsort, an adaptive stable sorting algorithm that exploits existing runs. The Python API guarantees sort stability; the particular algorithm is an implementation detail. Use `key=` rather than repeatedly calling expensive comparisons. Sorting n items is O(n log n) in the general case, with adaptive behavior on partially ordered input.

## 21. Depth-first search, iterative traversal, and cycle handling

Depth-first search (DFS) explores one branch deeply before backtracking. A recursive implementation mirrors the definition, but deep graphs can exceed Python's recursion limit. An explicit stack avoids dependence on the interpreter call stack.

```python
def depth_first_search(graph, start):
    visited = set()
    stack = [start]
    order = []

    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        order.append(node)
        stack.extend(reversed(graph[node]))
    return order
```

Marking a node when it is removed from the stack is correct here because the duplicate check prevents repeated expansion, though marking on push can avoid adding duplicates. If exact traversal order matters, neighbor push order matters because a stack is LIFO.

For cycle detection in a directed graph, a single visited set is not enough to distinguish a back edge from an edge to a fully processed vertex. Use three states: unseen, active (currently on the recursion path), and complete. An edge to an active vertex proves a directed cycle.

## 22. Weighted shortest paths with Dijkstra's algorithm

BFS finds shortest paths when every edge has equal cost. For non-negative weighted edges, Dijkstra's algorithm uses a min-heap to repeatedly expand the currently cheapest known frontier.

Core invariant: when a vertex is removed from the min-heap with its current best distance, that distance is final, provided all edge weights are non-negative. Negative edges invalidate this reasoning; use an algorithm designed for them, such as Bellman–Ford.

For an adjacency-list graph with a binary heap, a common bound is O((V + E) log V) time and O(V + E) space, with details depending on whether stale heap entries are allowed and how the graph is represented.

## 23. Union-find (disjoint-set union)

Union-find tracks a collection of non-overlapping groups. It supports:

- `find(x)`: identify the representative of x's group.
- `union(a, b)`: merge the groups containing a and b.
- `connected(a, b)`: test whether two items share a group.

With path compression and union by size/rank, operations have near-constant amortized cost, formally O(α(n)) per operation where α is the inverse Ackermann function. It is useful for connectivity queries, Kruskal's minimum spanning tree algorithm, and grouping problems.

## 24. A disciplined complexity analysis

For every algorithm, write down:

1. **Input model:** list, hash table, adjacency list, matrix, stream, or something else?
2. **Size variables:** n, V, E, k, or output length?
3. **Dominant operations:** comparisons, hash lookups, pointer/reference moves, heap operations, or recursive calls?
4. **Case:** best, expected/average, amortized, or worst?
5. **Auxiliary space:** what extra memory grows with the input?
6. **Output cost:** must the algorithm construct or return a result of size L?
7. **Assumptions:** sorted input, non-negative weights, hashable keys, bounded degree, and so on.

Example: membership in a list is O(n) because values may be checked one by one. Repeating that scan for each of n values can produce O(n²) duplicate detection. A set changes the expected membership cost to O(1), giving expected O(n) total time and O(n) extra space. That trade-off is not free: the set consumes memory and relies on hashability and ordinary hash distribution.

## 25. Testing algorithms: invariants and adversarial inputs

Do not test only the happy path. For each algorithm, identify its invariant and design tests that try to break it.

| Algorithm | Useful invariant | Adversarial cases |
|---|---|---|
| Binary search | Candidate interval still contains any possible match | Empty, one item, duplicates, absent target |
| BFS | Each discovered vertex has a shortest known unweighted path | Cycles, disconnected graph, multiple shortest paths |
| Dijkstra | Heap entry is a candidate distance; stale entries are ignored | Zero-weight edges, unreachable nodes, negative-edge rejection |
| Heap | Parent priority is no greater than child priority | Duplicate priorities, tied payloads |
| Hash-based counting | Equal keys map to equal counts | Repeated values, custom equality, unhashable input |

Prefer property-based tests when there are many combinations: for example, compare binary search against `target in values` on randomly generated sorted lists, or compare a custom sort against `sorted()`.

## 26. Extended labs, interview prompts, flashcards, quiz, and challenge

**Labs**
1. Implement a stack with a list and a FIFO queue with deque. State the operation costs.
2. Implement a monotonic stack solution for next-greater-element; explain why each element is pushed and popped at most once.
3. Implement iterative DFS and compare its traversal order with recursive DFS.
4. Implement Dijkstra using `heapq`; reject negative edge weights and test unreachable nodes.
5. Implement union-find with path compression and union by size.
6. Compare list membership with set membership on realistic data sizes using `timeit`; report the data and avoid claiming one machine's timing is universal.
7. Use a property-based test to compare a custom algorithm against a trusted built-in reference.

**Interview prompts**
- Explain why list append is amortized O(1), not worst-case O(1).
- What must be true of objects used as dictionary keys?
- Why does a hash collision not imply two keys are equal?
- Why is BFS shortest-path optimal for unweighted graphs?
- What breaks Dijkstra's algorithm when negative edge weights exist?
- How can a nested loop still be O(n) when each item is pushed and popped once?
- What does stable sorting mean, and when is it useful?
- What is the difference between auxiliary space and total space?
- When is a heap preferable to sorting all values?
- Why might an iterative DFS be safer than recursive DFS for an unbounded graph?

**Flashcards**
- Q: What does amortized O(1) append mean? A: Total append work over n appends is O(n), despite occasional expensive resizing.
- Q: What is the hash invariant? A: If a == b, then hash(a) == hash(b).
- Q: What is a collision? A: Different keys produce the same hash or probe location; equality still distinguishes keys.
- Q: What is a stable sort? A: Equal-key items keep their original relative order.
- Q: Which algorithm handles non-negative weighted shortest paths? A: Dijkstra's algorithm.
- Q: Why use union-find? A: Efficiently maintain and query disjoint connectivity groups.

**Mini quiz**
1. Why is `list.pop(0)` linear while `deque.popleft()` is approximately constant time?
2. Why should a dictionary key's hash/equality behavior remain stable while stored?
3. A monotonic-stack loop has a nested `while`. Explain how its total work can still be O(n).
4. What assumption lets Dijkstra finalize a node's shortest distance?
5. Why does a BFS implementation that copies a full path into every queue entry use more space than one with parent pointers?
6. Give an example where sorting is unnecessary because a heap can return the top k values more efficiently.

**Challenge — dependency-aware task planner:** represent tasks as a directed graph, detect dependency cycles, produce a valid topological order when one exists, and compute the earliest completion time when each task has a duration. Add a priority queue for ready tasks, tests for cycles and disconnected components, and a written complexity analysis in terms of V and E.

**Official references**
- [Python tutorial: data structures](https://docs.python.org/3/tutorial/datastructures.html)
- [Built-in types: sequence and mapping behavior](https://docs.python.org/3/library/stdtypes.html)
- [collections](https://docs.python.org/3/library/collections.html)
- [heapq](https://docs.python.org/3/library/heapq.html)
- [Sorting HOWTO](https://docs.python.org/3/howto/sorting.html)
- [timeit](https://docs.python.org/3/library/timeit.html)
- [Big-O notation](https://en.wikipedia.org/wiki/Big_O_notation)
