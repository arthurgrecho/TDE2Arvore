# -------------------------------------------------------------
# Implementação completa de uma Árvore 2-3 em Python
# Este código pode ser usado para o vídeo explicativo do trabalho
# Inclui: inserção, busca, remoção e balanceamento automático
# -------------------------------------------------------------

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

@dataclass
class Node23:
    keys: List[int] = field(default_factory=list)
    children: List['Node23'] = field(default_factory=list)
    parent: Optional['Node23'] = None

    def is_leaf(self):
        return len(self.children) == 0

    def find_child_index(self, key):
        if len(self.keys) == 1:
            return 0 if key < self.keys[0] else 1
        else:
            if key < self.keys[0]:
                return 0
            elif key < self.keys[1]:
                return 1
            else:
                return 2

    def insert_key_sorted(self, key):
        self.keys.append(key)
        self.keys.sort()

class Tree23:
    def __init__(self):
        self.root: Optional[Node23] = None

    def search(self, key) -> Optional[Node23]:
        node = self.root
        while node:
            if key in node.keys:
                return node
            if node.is_leaf():
                return None
            idx = node.find_child_index(key)
            node = node.children[idx]
        return None

    def insert(self, key):
        if self.root is None:
            self.root = Node23(keys=[key])
            return
        node = self.root
        while not node.is_leaf():
            idx = node.find_child_index(key)
            node = node.children[idx]
        node.insert_key_sorted(key)
        self._fix_overflow(node)

    def _split_node(self, node: Node23) -> Tuple[int, Node23, Node23]:
        k0, k1, k2 = node.keys
        left = Node23(keys=[k0], parent=node.parent)
        right = Node23(keys=[k2], parent=node.parent)
        if node.children:
            c = node.children
            left.children = [c[0], c[1]]
            right.children = [c[2], c[3]]
            for ch in left.children:
                ch.parent = left
            for ch in right.children:
                ch.parent = right
        return k1, left, right

    def _fix_overflow(self, node: Node23):
        while node and len(node.keys) == 3:
            promoted, left, right = self._split_node(node)
            if node.parent is None:
                new_root = Node23(keys=[promoted], children=[left, right], parent=None)
                left.parent = new_root
                right.parent = new_root
                self.root = new_root
                return
            else:
                parent = node.parent
                idx = parent.children.index(node)
                parent.children.pop(idx)
                parent.children.insert(idx, right)
                parent.children.insert(idx, left)
                left.parent = parent
                right.parent = parent
                parent.insert_key_sorted(promoted)
                node = parent

    def remove(self, key):
        node = self.root
        if node is None:
            return False
        target = self.search(key)
        if target is None:
            return False
        if not target.is_leaf():
            kidx = target.keys.index(key)
            pred_node = target.children[kidx]
            while not pred_node.is_leaf():
                pred_node = pred_node.children[-1]
            pred_key = pred_node.keys[-1]
            target.keys[kidx] = pred_key
            node = pred_node
            key = pred_key
        else:
            node = target
        if key in node.keys:
            node.keys.remove(key)
        else:
            return False
        self._fix_underflow(node)
        return True

    def _fix_underflow(self, node: Node23):
        if node is self.root:
            if node and len(node.keys) == 0:
                if node.children:
                    new_root = node.children[0]
                    new_root.parent = None
                    self.root = new_root
                else:
                    self.root = None
            return
        if len(node.keys) >= 1:
            return

        parent = node.parent
        idx = parent.children.index(node)
        left = parent.children[idx-1] if idx > 0 else None
        right = parent.children[idx+1] if idx + 1 < len(parent.children) else None

        if left and len(left.keys) >= 2:
            borrow_key = left.keys.pop(-1)
            parent_key = parent.keys[idx-1]
            node.keys.insert(0, parent_key)
            parent.keys[idx-1] = borrow_key
            if left.children:
                child = left.children.pop(-1)
                node.children.insert(0, child)
                child.parent = node
            return

        if right and len(right.keys) >= 2:
            borrow_key = right.keys.pop(0)
            parent_key = parent.keys[idx]
            node.keys.append(parent_key)
            parent.keys[idx] = borrow_key
            if right.children:
                child = right.children.pop(0)
                node.children.append(child)
                child.parent = node
            return

        if left:
            sep_key = parent.keys.pop(idx-1)
            left.keys.append(sep_key)
            left.keys.extend(node.keys)
            if node.children:
                for ch in node.children:
                    left.children.append(ch)
                    ch.parent = left
            parent.children.pop(idx)
            if len(parent.keys) == 0:
                self._fix_underflow(parent)
            return
        elif right:
            sep_key = parent.keys.pop(idx)
            node.keys.append(sep_key)
            node.keys.extend(right.keys)
            if right.children:
                for ch in right.children:
                    node.children.append(ch)
                    ch.parent = node
            parent.children.pop(idx+1)
            if len(parent.keys) == 0:
                self._fix_underflow(parent)
            return

    def pretty_print(self):
        def recurse(n: Node23, depth=0):
            print("  " * depth + str(n.keys))
            for c in n.children:
                recurse(c, depth+1)
        if not self.root:
            print("(vazia)")
        else:
            recurse(self.root)

# ---------------------- Demonstração ----------------------
if __name__ == "__main__":
    tree = Tree23()
    print("Inserindo: 10, 20, 30, 15\n")
    for k in [10, 20, 30, 15]:
        print(f"--> insert {k}")
        tree.insert(k)
        tree.pretty_print()
        print("---")

    print("\nBuscas: 15 (deve existir), 25 (não existe)\n")
    for q in [15, 25]:
        res = tree.search(q)
        print(f"search({q}) ->", "Encontrado" if res else "Não encontrado")

    print("\nRemovendo 15\n")
    tree.remove(15)
    tree.pretty_print()

    print("\nRemovendo 20 (raiz)\n")
    tree.remove(20)
    tree.pretty_print()

    print("\nEstado final da árvore:")
    tree.pretty_print()
