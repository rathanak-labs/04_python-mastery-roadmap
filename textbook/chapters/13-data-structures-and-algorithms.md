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
