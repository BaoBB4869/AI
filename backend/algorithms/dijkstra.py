import heapq

def dijkstra(graph, start, goal):
    """
    Thuật toán Dijkstra tìm đường đi ngắn nhất
    """
    pq = [(0, start)]
    dist = {start: 0}
    prev = {}

    while pq:
        cost, node = heapq.heappop(pq)

        if node == goal:
            break

        for n in graph.get(node, []):
            new_cost = cost + 1
            if n not in dist or new_cost < dist[n]:
                dist[n] = new_cost
                prev[n] = node
                heapq.heappush(pq, (new_cost, n))

    # Reconstruct path
    path = []
    cur = goal
    while cur in prev:
        path.append(cur)
        cur = prev[cur]

    path.append(start)
    return path[::-1]
