from collections import deque

def bfs(graph, start, goal):
    """
    Thuật toán BFS tìm đường đi ngắn nhất
    """
    queue = deque([[start]])
    visited = set()

    while queue:
        path = queue.popleft()
        node = path[-1]

        if node == goal:
            return path

        if node not in visited:
            visited.add(node)
            for n in graph.get(node, []):
                new = list(path)
                new.append(n)
                queue.append(new)

    return []
