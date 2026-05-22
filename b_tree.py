class BTreeNode:
    def __init__(self, leaf=True):
        self.keys = []
        self.children = []
        self.leaf = leaf


class BTree:
    def __init__(self, t):
        """t = minimum degree (t >= 2).  Max keys per node = 2t-1."""
        if t < 2:
            raise ValueError("Minimum degree t must be >= 2")
        self.t = t
        self.root = BTreeNode(leaf=True)

    # ------------------------------------------------------------------ search
    def search(self, key, node=None):
        """Return (node, index) if found, else None."""
        if node is None:
            node = self.root
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        if i < len(node.keys) and key == node.keys[i]:
            return (node, i)
        if node.leaf:
            return None
        return self.search(key, node.children[i])

    # ------------------------------------------------------------------ insert
    def insert(self, key):
        root = self.root
        # If root is full, split it first
        if len(root.keys) == 2 * self.t - 1:
            new_root = BTreeNode(leaf=False)
            new_root.children.append(self.root)
            self._split_child(new_root, 0)
            self.root = new_root
        self._insert_non_full(self.root, key)

    def _insert_non_full(self, node, key):
        i = len(node.keys) - 1
        if node.leaf:
            # Shift keys right to make room
            node.keys.append(None)
            while i >= 0 and key < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                i -= 1
            node.keys[i + 1] = key
        else:
            # Find the child to descend into
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1
            # Split the child if it is full
            if len(node.children[i].keys) == 2 * self.t - 1:
                self._split_child(node, i)
                if key > node.keys[i]:
                    i += 1
            self._insert_non_full(node.children[i], key)

    def _split_child(self, parent, i):
        """Split parent.children[i] (which is full) around its median key."""
        t = self.t
        child = parent.children[i]
        new_child = BTreeNode(leaf=child.leaf)

        # Promote median key to parent
        parent.keys.insert(i, child.keys[t - 1])
        parent.children.insert(i + 1, new_child)

        # Upper half of child's keys go to new_child
        new_child.keys = child.keys[t:]
        child.keys = child.keys[: t - 1]

        # Move children if not a leaf
        if not child.leaf:
            new_child.children = child.children[t:]
            child.children = child.children[:t]

    # ------------------------------------------------------------------ delete
    def delete(self, key):
        self._delete(self.root, key)
        # If root became empty after deletion, shrink tree height
        if len(self.root.keys) == 0 and not self.root.leaf:
            self.root = self.root.children[0]

    def _delete(self, node, key):
        t = self.t
        i = self._find_key_index(node, key)

        if i < len(node.keys) and node.keys[i] == key:
            # Key is in this node
            if node.leaf:
                node.keys.pop(i)
            else:
                self._delete_from_internal(node, i)
        else:
            # Key is not in this node
            if node.leaf:
                return  # key not present
            # Ensure child has at least t keys before descending
            child_at_end = i == len(node.keys)
            if len(node.children[i].keys) < t:
                self._fill_child(node, i)
                # After fill, the index might have shifted
                if child_at_end and i > len(node.keys):
                    i -= 1
            self._delete(node.children[i], key)

    def _find_key_index(self, node, key):
        i = 0
        while i < len(node.keys) and node.keys[i] < key:
            i += 1
        return i

    def _delete_from_internal(self, node, i):
        key = node.keys[i]
        t = self.t
        left_child = node.children[i]
        right_child = node.children[i + 1]

        if len(left_child.keys) >= t:
            # Replace with inorder predecessor
            pred = self._get_predecessor(left_child)
            node.keys[i] = pred
            self._delete(left_child, pred)
        elif len(right_child.keys) >= t:
            # Replace with inorder successor
            succ = self._get_successor(right_child)
            node.keys[i] = succ
            self._delete(right_child, succ)
        else:
            # Merge left_child, key, right_child
            self._merge_children(node, i)
            self._delete(left_child, key)

    def _get_predecessor(self, node):
        while not node.leaf:
            node = node.children[-1]
        return node.keys[-1]

    def _get_successor(self, node):
        while not node.leaf:
            node = node.children[0]
        return node.keys[0]

    def _fill_child(self, node, i):
        t = self.t
        if i > 0 and len(node.children[i - 1].keys) >= t:
            self._borrow_from_prev(node, i)
        elif i < len(node.keys) and len(node.children[i + 1].keys) >= t:
            self._borrow_from_next(node, i)
        else:
            if i < len(node.keys):
                self._merge_children(node, i)
            else:
                self._merge_children(node, i - 1)

    def _borrow_from_prev(self, node, i):
        child = node.children[i]
        sibling = node.children[i - 1]
        child.keys.insert(0, node.keys[i - 1])
        node.keys[i - 1] = sibling.keys.pop()
        if not sibling.leaf:
            child.children.insert(0, sibling.children.pop())

    def _borrow_from_next(self, node, i):
        child = node.children[i]
        sibling = node.children[i + 1]
        child.keys.append(node.keys[i])
        node.keys[i] = sibling.keys.pop(0)
        if not sibling.leaf:
            child.children.append(sibling.children.pop(0))

    def _merge_children(self, node, i):
        """Merge children[i+1] into children[i], pulling down node.keys[i]."""
        left = node.children[i]
        right = node.children[i + 1]
        left.keys.append(node.keys.pop(i))
        left.keys.extend(right.keys)
        if not left.leaf:
            left.children.extend(right.children)
        node.children.pop(i + 1)

    # --------------------------------------------------------------- traversals
    def inorder(self):
        """Return all keys in sorted order."""
        result = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, node, result):
        if node.leaf:
            result.extend(node.keys)
        else:
            for i in range(len(node.keys)):
                self._inorder(node.children[i], result)
                result.append(node.keys[i])
            self._inorder(node.children[-1], result)

    def print_tree(self, node=None, level=0, prefix="Root: "):
        """Pretty-print the tree structure."""
        if node is None:
            node = self.root
        print(" " * (level * 4) + prefix + str(node.keys))
        if not node.leaf:
            for idx, child in enumerate(node.children):
                self.print_tree(child, level + 1, prefix=f"Child[{idx}]: ")
