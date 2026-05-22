"""
main.py  —  Demonstrations for all data structures
===================================================
  BST, AVL Tree, B-Tree, B+ Tree, BFS, DFS
"""

from bst import BST
from avl_tree import AVLTree
from b_tree import BTree
from b_plus_tree import BPlusTree
from graph_traversal import Graph


def separator(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


# ─────────────────────────────────────────────────────────────
#  1. Binary Search Tree
# ─────────────────────────────────────────────────────────────
separator("Binary Search Tree (BST)")

bst = BST()
keys = [50, 30, 70, 20, 40, 60, 80, 10, 35]
for k in keys:
    bst.insert(k)

print(f"Inserted:   {keys}")
print(f"Inorder:    {bst.inorder()}")  # sorted
print(f"Preorder:   {bst.preorder()}")
print(f"Postorder:  {bst.postorder()}")
print(f"Height:     {bst.height()}")
print(f"Search 40:  {'Found' if bst.search(40) else 'Not found'}")
print(f"Search 99:  {'Found' if bst.search(99) else 'Not found'}")

bst.delete(30)
print(f"After delete(30): {bst.inorder()}")

bst.delete(50)
print(f"After delete(50): {bst.inorder()}")


# ─────────────────────────────────────────────────────────────
#  2. AVL Tree
# ─────────────────────────────────────────────────────────────
separator("AVL Tree")

avl = AVLTree()
keys = [10, 20, 30, 40, 50, 25]
for k in keys:
    avl.insert(k)

print(f"Inserted:  {keys}")
print(f"Inorder:   {avl.inorder()}")  # sorted
print(f"Preorder:  {avl.preorder()}")
print(f"Height:    {avl.height()}  (would be 5 without balancing)")
print(f"Search 25: {'Found' if avl.search(25) else 'Not found'}")

avl.delete(40)
print(f"After delete(40) inorder:  {avl.inorder()}")
print(f"Height after delete: {avl.height()}")


# ─────────────────────────────────────────────────────────────
#  3. B-Tree  (minimum degree t=3 → max 5 keys per node)
# ─────────────────────────────────────────────────────────────
separator("B-Tree  (t = 3)")

bt = BTree(t=3)
keys = [10, 20, 5, 6, 12, 30, 7, 17, 3, 1, 8, 25, 14, 28]
for k in keys:
    bt.insert(k)

print(f"Inserted: {sorted(keys)}")
print(f"Inorder:  {bt.inorder()}")
print(f"Search 17: {'Found' if bt.search(17) else 'Not found'}")
print(f"Search 99: {'Found' if bt.search(99) else 'Not found'}")

print("\nTree structure:")
bt.print_tree()

bt.delete(6)
bt.delete(20)
print(f"\nAfter delete(6) and delete(20): {bt.inorder()}")


# ─────────────────────────────────────────────────────────────
#  4. B+ Tree  (order = 4 → max 3 keys per node)
# ─────────────────────────────────────────────────────────────
separator("B+ Tree  (order = 4)")

bpt = BPlusTree(order=4)
data = [(k, f"val_{k}") for k in [5, 15, 25, 35, 45, 10, 20, 30, 40, 50, 3, 8]]
for k, v in data:
    bpt.insert(k, v)

print(f"Inserted keys: {sorted(k for k, _ in data)}")
print(f"\nAll leaves (linked list traversal):")
for k, v in bpt.get_all_leaves():
    print(f"  key={k}  value={v}")

print(f"\nSearch 20: {bpt.search(20)}")
print(f"Search 99: {bpt.search(99)}")

print(f"\nRange query [10, 35]: {bpt.range_query(10, 35)}")

print("\nTree structure:")
bpt.print_tree()


# ─────────────────────────────────────────────────────────────
#  5. BFS  (Breadth-First Search)
# ─────────────────────────────────────────────────────────────
separator("BFS — Breadth-First Search")

g = Graph(directed=False)
edges = [(1, 2), (1, 3), (2, 4), (2, 5), (3, 6), (3, 7)]
for u, v in edges:
    g.add_edge(u, v)

print(g)
print(f"BFS from 1:      {g.bfs(1)}")
print(f"BFS levels:      {g.bfs_levels(1)}")
print(f"Shortest path 1→6: {g.shortest_path(1, 6)}")
print(f"Shortest path 4→7: {g.shortest_path(4, 7)}")


# ─────────────────────────────────────────────────────────────
#  6. DFS  (Depth-First Search)
# ─────────────────────────────────────────────────────────────
separator("DFS — Depth-First Search")

print(f"DFS recursive from 1:  {g.dfs_recursive(1)}")
print(f"DFS iterative from 1:  {g.dfs_iterative(1)}")

dfs_info = g.dfs_all(1)
print("\nDFS timestamps (discovery / finish):")
for v, info in sorted(dfs_info.items()):
    print(
        f"  vertex {v}: discovery={info['discovery']:2d}  finish={info['finish']:2d}  parent={info['parent']}"
    )

print(f"\nConnected components: {g.connected_components()}")
print(f"Has cycle: {g.has_cycle_undirected()}")


# ─────────────────────────────────────────────────────────────
#  7. DFS on a directed graph — topological sort
# ─────────────────────────────────────────────────────────────
separator("DFS — Topological Sort (Directed Acyclic Graph)")

dag = Graph(directed=True)
dag_edges = [
    ("undershorts", "pants"),
    ("undershorts", "shoes"),
    ("pants", "belt"),
    ("pants", "shoes"),
    ("belt", "jacket"),
    ("shirt", "belt"),
    ("shirt", "tie"),
    ("tie", "jacket"),
    ("socks", "shoes"),
    ("watch", "jacket"),  # standalone dependency
]
for u, v in dag_edges:
    dag.add_edge(u, v)
dag.add_vertex("watch")

print(dag)
topo = dag.topological_sort()
print(f"\nTopological order:\n  {' → '.join(topo)}")
