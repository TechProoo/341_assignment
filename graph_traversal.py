from collections import deque


class Graph:
    def __init__(self, directed=False):
        self.adj = {}  # vertex → list of neighbours
        self.directed = directed

    # --------------------------------------------------------- graph building
    def add_vertex(self, v):
        if v not in self.adj:
            self.adj[v] = []

    def add_edge(self, u, v):
        self.add_vertex(u)
        self.add_vertex(v)
        self.adj[u].append(v)
        if not self.directed:
            self.adj[v].append(u)

    def vertices(self):
        return list(self.adj.keys())

    def edges(self):
        seen = set()
        result = []
        for u in self.adj:
            for v in self.adj[u]:
                edge = (u, v) if self.directed else tuple(sorted((u, v)))
                if edge not in seen:
                    seen.add(edge)
                    result.append(edge)
        return result

    # ------------------------------------------------------------------- BFS
    def bfs(self, start):
        """
        Breadth-First Search from `start`.
        Returns the list of vertices in BFS visit order.
        """
        if start not in self.adj:
            return []
        visited = {start}
        queue = deque([start])
        order = []
        while queue:
            vertex = queue.popleft()
            order.append(vertex)
            for neighbour in self.adj[vertex]:
                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.append(neighbour)
        return order

    def bfs_levels(self, start):
        """
        BFS that also returns the level (distance) of each reachable vertex.
        Returns dict {vertex: level}.
        """
        if start not in self.adj:
            return {}
        levels = {start: 0}
        queue = deque([start])
        while queue:
            vertex = queue.popleft()
            for neighbour in self.adj[vertex]:
                if neighbour not in levels:
                    levels[neighbour] = levels[vertex] + 1
                    queue.append(neighbour)
        return levels

    def shortest_path(self, start, end):
        """
        BFS-based shortest path (unweighted).
        Returns list of vertices from start to end, or None if unreachable.
        """
        if start not in self.adj or end not in self.adj:
            return None
        parent = {start: None}
        queue = deque([start])
        while queue:
            vertex = queue.popleft()
            if vertex == end:
                # Reconstruct path
                path = []
                while vertex is not None:
                    path.append(vertex)
                    vertex = parent[vertex]
                return path[::-1]
            for neighbour in self.adj[vertex]:
                if neighbour not in parent:
                    parent[neighbour] = vertex
                    queue.append(neighbour)
        return None  # no path found

    # ------------------------------------------------------------------- DFS
    def dfs_recursive(self, start):
        """
        Recursive DFS from `start`.
        Returns the list of vertices in DFS visit order.
        """
        if start not in self.adj:
            return []
        visited = set()
        order = []
        self._dfs_recursive(start, visited, order)
        return order

    def _dfs_recursive(self, vertex, visited, order):
        visited.add(vertex)
        order.append(vertex)
        for neighbour in self.adj[vertex]:
            if neighbour not in visited:
                self._dfs_recursive(neighbour, visited, order)

    def dfs_iterative(self, start):
        """
        Iterative DFS from `start` using an explicit stack.
        Returns the list of vertices in DFS visit order.
        """
        if start not in self.adj:
            return []
        visited = set()
        stack = [start]
        order = []
        while stack:
            vertex = stack.pop()
            if vertex not in visited:
                visited.add(vertex)
                order.append(vertex)
                # Push neighbours in reverse order so the first neighbour
                # is processed first (mirrors recursive DFS)
                for neighbour in reversed(self.adj[vertex]):
                    if neighbour not in visited:
                        stack.append(neighbour)
        return order

    def dfs_all(self, start):
        """
        DFS that also records discovery time, finish time, and parent (DFS tree).
        Returns dict: {vertex: {'discovery': int, 'finish': int, 'parent': vertex|None}}
        """
        if start not in self.adj:
            return {}
        info = {}
        timer = [0]  # mutable so nested function can modify it

        def visit(v, parent):
            timer[0] += 1
            info[v] = {"discovery": timer[0], "finish": None, "parent": parent}
            for neighbour in self.adj[v]:
                if neighbour not in info:
                    visit(neighbour, v)
            timer[0] += 1
            info[v]["finish"] = timer[0]

        visit(start, None)
        return info

    # ------------------------------------------------- connected components
    def connected_components(self):
        """
        Return a list of connected components (each component is a list of vertices).
        Uses DFS.  Works for undirected graphs.
        """
        visited = set()
        components = []
        for vertex in self.adj:
            if vertex not in visited:
                component = []
                self._dfs_recursive(vertex, visited, component)
                components.append(component)
        return components

    def has_cycle_undirected(self):
        """Detect a cycle in an undirected graph using DFS."""
        visited = set()

        def dfs(v, parent):
            visited.add(v)
            for neighbour in self.adj[v]:
                if neighbour not in visited:
                    if dfs(neighbour, v):
                        return True
                elif neighbour != parent:
                    return True
            return False

        for vertex in self.adj:
            if vertex not in visited:
                if dfs(vertex, None):
                    return True
        return False

    def topological_sort(self):
        """
        Topological sort via DFS (only meaningful for directed acyclic graphs).
        Returns vertices in topological order.
        """
        visited = set()
        stack = []

        def dfs(v):
            visited.add(v)
            for neighbour in self.adj[v]:
                if neighbour not in visited:
                    dfs(neighbour)
            stack.append(v)

        for vertex in self.adj:
            if vertex not in visited:
                dfs(vertex)
        return stack[::-1]

    def __repr__(self):
        lines = []
        for v in self.adj:
            lines.append(f"  {v}: {self.adj[v]}")
        kind = "Directed" if self.directed else "Undirected"
        return f"{kind} Graph {{\n" + "\n".join(lines) + "\n}"
