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
