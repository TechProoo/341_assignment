class BPlusNode:
    def __init__(self, leaf=True):
        self.keys = []
        # leaf node  → children holds the associated values (parallel to keys)
        # internal   → children holds child BPlusNode pointers
        self.children = []
        self.leaf = leaf
        self.next = None  # linked list pointer for leaf nodes only


class BPlusTree:
    def __init__(self, order=4):
        """order = max keys per node (must be >= 2)."""
        if order < 2:
            raise ValueError("Order must be >= 2")
        self.order = order
        self.root = BPlusNode(leaf=True)

    # ------------------------------------------------------------------ search
    def search(self, key):
        """Return the value stored for key, or None if not found."""
        leaf = self._find_leaf(self.root, key)
        for i, k in enumerate(leaf.keys):
            if k == key:
                return leaf.children[i]
        return None

    def _find_leaf(self, node, key):
        if node.leaf:
            return node
        for i, k in enumerate(node.keys):
            if key < k:
                return self._find_leaf(node.children[i], key)
        return self._find_leaf(node.children[-1], key)

    # ------------------------------------------------------------------ insert
    def insert(self, key, value=None):
        """Insert key with optional value.  If value is None, key is its own value."""
        if value is None:
            value = key
        split_result = self._insert_recursive(self.root, key, value)
        if split_result is not None:
            # Root was split; create a new root
            mid_key, new_node = split_result
            new_root = BPlusNode(leaf=False)
            new_root.keys = [mid_key]
            new_root.children = [self.root, new_node]
            self.root = new_root

    def _insert_recursive(self, node, key, value):
        """
        Recursively insert key/value.
        Returns (mid_key, new_node) if a split occurred at this level, else None.
        """
        if node.leaf:
            self._insert_in_leaf(node, key, value)
            if len(node.keys) >= self.order:
                return self._split_leaf(node)
            return None

        # Find the appropriate child
        i = len(node.keys)
        for j, k in enumerate(node.keys):
            if key < k:
                i = j
                break

        split_result = self._insert_recursive(node.children[i], key, value)
        if split_result is not None:
            mid_key, new_child = split_result
            node.keys.insert(i, mid_key)
            node.children.insert(i + 1, new_child)
            if len(node.keys) >= self.order:
                return self._split_internal(node)
        return None

    def _insert_in_leaf(self, leaf, key, value):
        i = 0
        while i < len(leaf.keys) and leaf.keys[i] < key:
            i += 1
        leaf.keys.insert(i, key)
        leaf.children.insert(i, value)

    def _split_leaf(self, leaf):
        """
        Split leaf into two halves.
        The first key of the right half is copied up to the parent.
        """
        mid = (len(leaf.keys) + 1) // 2
        new_leaf = BPlusNode(leaf=True)
        new_leaf.keys = leaf.keys[mid:]
        new_leaf.children = leaf.children[mid:]
        leaf.keys = leaf.keys[:mid]
        leaf.children = leaf.children[:mid]
        # Maintain leaf linked list
        new_leaf.next = leaf.next
        leaf.next = new_leaf
        return new_leaf.keys[0], new_leaf  # copy up first key of right leaf

    def _split_internal(self, node):
        """
        Split an internal node.
        The middle key is pushed up (not copied) to the parent.
        """
        mid = len(node.keys) // 2
        mid_key = node.keys[mid]
        new_node = BPlusNode(leaf=False)
        new_node.keys = node.keys[mid + 1 :]
        new_node.children = node.children[mid + 1 :]
        node.keys = node.keys[:mid]
        node.children = node.children[: mid + 1]
        return mid_key, new_node  # push up middle key

    # ------------------------------------------------------- range / iteration
    def range_query(self, start, end):
        """Return list of (key, value) pairs where start <= key <= end."""
        leaf = self._find_leaf(self.root, start)
        result = []
        while leaf is not None:
            for i, k in enumerate(leaf.keys):
                if k > end:
                    return result
                if k >= start:
                    result.append((k, leaf.children[i]))
            leaf = leaf.next
        return result

    def get_all_leaves(self):
        """Traverse the leaf linked list and return all (key, value) pairs."""
        node = self.root
        while not node.leaf:
            node = node.children[0]
        result = []
        while node is not None:
            for k, v in zip(node.keys, node.children):
                result.append((k, v))
            node = node.next
        return result

    # ---------------------------------------------------------------- display
    def print_tree(self, node=None, level=0, prefix="Root: "):
        """Pretty-print the tree structure (keys only)."""
        if node is None:
            node = self.root
        tag = "(L)" if node.leaf else "(I)"
        print(" " * (level * 4) + prefix + tag + " " + str(node.keys))
        if not node.leaf:
            for idx, child in enumerate(node.children):
                self.print_tree(child, level + 1, prefix=f"Child[{idx}]: ")
