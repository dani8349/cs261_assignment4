# OSU Email: wilsond5@oregonstate.edu
# Course: CS261 - Data Structures
# Assignment: 4
# Due Date: 2/23/2026
# Description: Implementation of an AVL Tree that inherits from a Binary Search Tree. This class maintains self-balancing properties by performing rotations (Left, Right, LR, RL) after every addition and removal, utilizing node height and balance factors


import random
from queue_and_stack import Queue, Stack
from bst import BSTNode, BST


class AVLNode(BSTNode):
    """
    AVL Tree Node class. Inherits from BSTNode
    DO NOT CHANGE THIS CLASS IN ANY WAY
    """

    def __init__(self, value: object) -> None:
        """
        Initialize a new AVL node
        DO NOT CHANGE THIS METHOD IN ANY WAY
        """
        # call __init__() from parent class
        super().__init__(value)

        # new variables needed for AVL
        self.parent = None
        self.height = 0

    def __str__(self) -> str:
        """
        Override string method
        DO NOT CHANGE THIS METHOD IN ANY WAY
        """
        return 'AVL Node: {}'.format(self.value)


def _get_height(node: AVLNode) -> int:
    """Returns node height or -1 if None."""
    return node.height if node else -1


class AVL(BST):
    """AVL Tree class. Inherits from BST"""

    def __init__(self, start_tree=None) -> None:
        """
        Initialize a new AVL Tree
        DO NOT CHANGE THIS METHOD IN ANY WAY
        """
        # call __init__() from parent class
        super().__init__(start_tree)

    def __str__(self) -> str:
        """
        Override string method; display in pre-order
        DO NOT CHANGE THIS METHOD IN ANY WAY
        """
        values = []
        super()._str_helper(self._root, values)
        return "AVL pre-order { " + ", ".join(values) + " }"

    def is_valid_avl(self) -> bool:
        """
        Perform pre-order traversal of the tree. Return False if there
        are any problems with attributes of any of the nodes in the tree.

        This is intended to be a troubleshooting 'helper' method to help
        find any inconsistencies in the tree after the add() or remove()
        operations. Review the code to understand what this method is
        checking and how it determines whether the AVL tree is correct.

        DO NOT CHANGE THIS METHOD IN ANY WAY
        """
        stack = Stack()
        stack.push(self._root)
        while not stack.is_empty():
            node = stack.pop()
            if node:
                # check for correct height (relative to children)
                left = node.left.height if node.left else -1
                right = node.right.height if node.right else -1
                if node.height != 1 + max(left, right):
                    return False

                if node.parent:
                    # parent and child pointers are in sync
                    if node.value < node.parent.value:
                        check_node = node.parent.left
                    else:
                        check_node = node.parent.right
                    if check_node != node:
                        return False
                else:
                    # NULL parent is only allowed on the root of the tree
                    if node != self._root:
                        return False
                stack.push(node.right)
                stack.push(node.left)
        return True

    # ---------------------------------------------------------------------- #

    def add(self, value: object) -> None:
        """
        Adds a new value to the tree and maintains AVL balance.
        """
        if self._root is None:
            self._root = AVLNode(value)
            return

        # BST insertion with duplicate check and parent pointers
        curr = self._root
        parent = None
        while curr:
            parent = curr
            if value < curr.value:
                curr = curr.left
            elif value > curr.value:
                curr = curr.right
            else:
                # Duplicate value found - ignore
                return

        new_node = AVLNode(value)
        new_node.parent = parent
        if value < parent.value:
            parent.left = new_node
        else:
            parent.right = new_node

        # Rebalance from the new node up to the root
        node_to_rebalance = new_node.parent
        while node_to_rebalance:
            self._rebalance(node_to_rebalance)
            node_to_rebalance = node_to_rebalance.parent

    def remove(self, value: object) -> bool:
        """
        Removes a value from the AVL tree and rebalances.
        """
        node_to_remove = self._root
        while node_to_remove and node_to_remove.value != value:
            if value < node_to_remove.value:
                node_to_remove = node_to_remove.left
            else:
                node_to_remove = node_to_remove.right

        if node_to_remove is None:
            return False

        parent = node_to_remove.parent

        if not node_to_remove.left and not node_to_remove.right:
            self._remove_no_subtrees(parent, node_to_remove)
            rebalance_start = parent
        elif node_to_remove.left and node_to_remove.right:
            rebalance_start = self._remove_two_subtrees(parent, node_to_remove)
        else:
            self._remove_one_subtree(parent, node_to_remove)
            rebalance_start = parent

        # Rebalance up to the root
        while rebalance_start:
            self._rebalance(rebalance_start)
            rebalance_start = rebalance_start.parent

        return True

    def _remove_no_subtrees(self, remove_parent: AVLNode, remove_node: AVLNode) -> None:
        """
        Removes a leaf node and handles parent pointers.
        """
        if remove_parent is None:
            self._root = None
        elif remove_parent.left == remove_node:
            remove_parent.left = None
        else:
            remove_parent.right = None

    def _remove_one_subtree(self, remove_parent: AVLNode, remove_node: AVLNode) -> None:
        """
        Removes a node with one child and updates the child's parent pointer.
        """
        child = remove_node.left if remove_node.left else remove_node.right

        if remove_parent is None:
            self._root = child
        elif remove_parent.left == remove_node:
            remove_parent.left = child
        else:
            remove_parent.right = child

        # Update the child's parent pointer
        if child:
            child.parent = remove_parent

    def _remove_two_subtrees(self, remove_parent: AVLNode, remove_node: AVLNode) -> AVLNode:
        """
        Removes node with two children by replacing with inorder successor.
        Returns the node where rebalancing should start.
        """
        successor = remove_node.right
        while successor.left:
            successor = successor.left

        successor_value = successor.value
        s_parent = successor.parent

        rebalance_node = s_parent if s_parent != remove_node else remove_node

        # Remove the successor node
        if successor.right:
            self._remove_one_subtree(successor.parent, successor)
        else:
            self._remove_no_subtrees(successor.parent, successor)

        remove_node.value = successor_value
        return rebalance_node

    def _balance_factor(self, node: AVLNode) -> int:
        """Calculates balance factor (left height - right height)."""
        if not node:
            return 0
        return _get_height(node.left) - _get_height(node.right)

    def _get_height(self, node: AVLNode) -> int:
        return node.height if node else -1

    def _update_height(self, node: AVLNode) -> None:
        """Updates height based on children's heights."""
        node.height = 1 + max(self._get_height(node.left), self._get_height(node.right))

    def _rotate_left(self, node: AVLNode) -> AVLNode:
        """Performs a left rotation around the node."""
        child = node.right
        node.right = child.left
        if node.right:
            node.right.parent = node

        child.parent = node.parent
        if node.parent is None:
            self._root = child
        elif node == node.parent.left:
            node.parent.left = child
        else:
            node.parent.right = child

        child.left = node
        node.parent = child

        self._update_height(node)
        self._update_height(child)
        return child

    def _rotate_right(self, node: AVLNode) -> AVLNode:
        """Performs a right rotation around the node."""
        child = node.left
        node.left = child.right
        if node.left:
            node.left.parent = node

        child.parent = node.parent
        if node.parent is None:
            self._root = child
        elif node == node.parent.left:
            node.parent.left = child
        else:
            node.parent.right = child

        child.right = node
        node.parent = child

        self._update_height(node)
        self._update_height(child)
        return child

    def _rebalance(self, node: AVLNode) -> None:
        """Identifies imbalance and applies appropriate rotations."""
        bf = self._balance_factor(node)

        if bf < -1:  # Right heavy
            if self._balance_factor(node.right) > 0:  # RL Case
                self._rotate_right(node.right)
            self._rotate_left(node)
        elif bf > 1:  # Left heavy
            if self._balance_factor(node.left) < 0:  # LR Case
                self._rotate_left(node.left)
            self._rotate_right(node)
        else:
            self._update_height(node)

# ------------------- BASIC TESTING -----------------------------------------


if __name__ == '__main__':

    print("\nPDF - method add() example 1")
    print("----------------------------")
    test_cases = (
        (1, 2, 3),  # RR
        (3, 2, 1),  # LL
        (1, 3, 2),  # RL
        (3, 1, 2),  # LR
    )
    for case in test_cases:
        tree = AVL(case)
        print(tree)
        tree.print_tree()

    print("\nPDF - method add() example 2")
    print("----------------------------")
    test_cases = (
        (10, 20, 30, 40, 50),   # RR, RR
        (10, 20, 30, 50, 40),   # RR, RL
        (30, 20, 10, 5, 1),     # LL, LL
        (30, 20, 10, 1, 5),     # LL, LR
        (5, 4, 6, 3, 7, 2, 8),  # LL, RR
        (range(0, 30, 3)),
        (range(0, 31, 3)),
        (range(0, 34, 3)),
        (range(10, -10, -2)),
        ('A', 'B', 'C', 'D', 'E'),
        (1, 1, 1, 1),
    )
    for case in test_cases:
        tree = AVL(case)
        print('INPUT  :', case)
        print('RESULT :', tree)

    print("\nPDF - method add() example 3")
    print("----------------------------")
    for _ in range(100):
        case = list(set(random.randrange(1, 20000) for _ in range(900)))
        tree = AVL()
        for value in case:
            tree.add(value)
        if not tree.is_valid_avl():
            raise Exception("PROBLEM WITH ADD OPERATION")
    print('add() stress test finished')

    print("\nPDF - method remove() example 1")
    print("-------------------------------")
    test_cases = (
        ((1, 2, 3), 1),  # no AVL rotation
        ((1, 2, 3), 2),  # no AVL rotation
        ((1, 2, 3), 3),  # no AVL rotation
        ((50, 40, 60, 30, 70, 20, 80, 45), 0),
        ((50, 40, 60, 30, 70, 20, 80, 45), 45),  # no AVL rotation
        ((50, 40, 60, 30, 70, 20, 80, 45), 40),  # no AVL rotation
        ((50, 40, 60, 30, 70, 20, 80, 45), 30),  # no AVL rotation
    )
    for case, del_value in test_cases:
        tree = AVL(case)
        print('INPUT  :', tree, 'DEL:', del_value)
        tree.remove(del_value)
        print('RESULT :', tree)

    print("\nPDF - method remove() example 2")
    print("-------------------------------")
    test_cases = (
        ((50, 40, 60, 30, 70, 20, 80, 45), 20),  # RR
        ((50, 40, 60, 30, 70, 20, 80, 15), 40),  # LL
        ((50, 40, 60, 30, 70, 20, 80, 35), 20),  # RL
        ((50, 40, 60, 30, 70, 20, 80, 25), 40),  # LR
    )
    for case, del_value in test_cases:
        tree = AVL(case)
        print('INPUT  :', tree, 'DEL:', del_value)
        tree.print_tree()
        tree.remove(del_value)
        print('RESULT :', tree)
        tree.print_tree()
        print('')

    print("\nPDF - method remove() example 3")
    print("-------------------------------")
    case = range(-9, 16, 2)
    tree = AVL(case)
    for del_value in case:
        print('INPUT  :', tree, del_value)
        tree.remove(del_value)
        print('RESULT :', tree)

    print("\nPDF - method remove() example 4")
    print("-------------------------------")
    case = range(0, 34, 3)
    tree = AVL(case)
    for _ in case[:-2]:
        root_value = tree.get_root().value
        print('INPUT  :', tree, root_value)
        tree.remove(root_value)
        print('RESULT :', tree)

    print("\nPDF - method remove() example 5")
    print("-------------------------------")
    for _ in range(100):
        case = list(set(random.randrange(1, 20000) for _ in range(900)))
        tree = AVL(case)
        for value in case[::2]:
            tree.remove(value)
        if not tree.is_valid_avl():
            raise Exception("PROBLEM WITH REMOVE OPERATION")
    print('remove() stress test finished')

    print("\nPDF - method contains() example 1")
    print("---------------------------------")
    tree = AVL([10, 5, 15])
    print(tree.contains(15))
    print(tree.contains(-10))
    print(tree.contains(15))

    print("\nPDF - method contains() example 2")
    print("---------------------------------")
    tree = AVL()
    print(tree.contains(0))

    print("\nPDF - method inorder_traversal() example 1")
    print("---------------------------------")
    tree = AVL([10, 20, 5, 15, 17, 7, 12])
    print(tree.inorder_traversal())

    print("\nPDF - method inorder_traversal() example 2")
    print("---------------------------------")
    tree = AVL([8, 10, -4, 5, -1])
    print(tree.inorder_traversal())

    print("\nPDF - method find_min() example 1")
    print("---------------------------------")
    tree = AVL([10, 20, 5, 15, 17, 7, 12])
    print(tree)
    print("Minimum value is:", tree.find_min())

    print("\nPDF - method find_min() example 2")
    print("---------------------------------")
    tree = AVL([8, 10, -4, 5, -1])
    print(tree)
    print("Minimum value is:", tree.find_min())

    print("\nPDF - method find_max() example 1")
    print("---------------------------------")
    tree = AVL([10, 20, 5, 15, 17, 7, 12])
    print(tree)
    print("Maximum value is:", tree.find_max())

    print("\nPDF - method find_max() example 2")
    print("---------------------------------")
    tree = AVL([8, 10, -4, 5, -1])
    print(tree)
    print("Maximum value is:", tree.find_max())

    print("\nPDF - method is_empty() example 1")
    print("---------------------------------")
    tree = AVL([10, 20, 5, 15, 17, 7, 12])
    print("Tree is empty:", tree.is_empty())

    print("\nPDF - method is_empty() example 2")
    print("---------------------------------")
    tree = AVL()
    print("Tree is empty:", tree.is_empty())

    print("\nPDF - method make_empty() example 1")
    print("---------------------------------")
    tree = AVL([10, 20, 5, 15, 17, 7, 12])
    print("Tree before make_empty():", tree)
    tree.make_empty()
    print("Tree after make_empty(): ", tree)

    print("\nPDF - method make_empty() example 2")
    print("---------------------------------")
    tree = AVL()
    print("Tree before make_empty():", tree)
    tree.make_empty()
    print("Tree after make_empty(): ", tree)
