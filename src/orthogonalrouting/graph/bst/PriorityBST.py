
from typing import Any
from typing import cast
from typing import Optional

from logging import Logger
from logging import getLogger

from dataclasses import dataclass

from orthogonalrouting.graph.Node import NO_NODE
from orthogonalrouting.graph.Node import Node
from orthogonalrouting.graph.interfaces.INode import INode

from orthogonalrouting.graph.Nodes import Nodes

from orthogonalrouting.graph.bst.IPriorityBST import IPriorityBST

type OptionalBSTNode = Optional['PriorityBSTNode']

NO_PRIORITY_BST_NODE: OptionalBSTNode = None


@dataclass
class PriorityBSTNode:
    """
    Tree node for PriorityBST.

    parent, left, and right are Optional because:
    - The root node has no parent (None).
    - Leaf nodes have no left or right child (None).
    - Nodes with only one child have the other set to None.
    """

    data:    Any             = None
    border:  int             = 0
    parent:  OptionalBSTNode = NO_PRIORITY_BST_NODE
    left:    OptionalBSTNode = NO_PRIORITY_BST_NODE
    right:   OptionalBSTNode = NO_PRIORITY_BST_NODE


class PriorityBST(IPriorityBST):

    def __init__(self):

        super().__init__()
        self.logger: Logger = getLogger(__name__)

        self._root:  OptionalBSTNode = NO_PRIORITY_BST_NODE
        self._count: int             = 0
        self._nodes: Nodes           = Nodes([])

    @property
    def rootBSTNode(self) -> OptionalBSTNode:
        return self._root

    @property
    def root(self) -> INode:
        assert self._root is not None
        return self._root.data

    @property
    def count(self) -> int:
        return self._count

    @count.setter
    def count(self, count: int):
        self._count = count

    @property
    def isEmpty(self) -> bool:

        ans: bool = False
        if self._count == 0 and self._root is None:
            ans = True

        return ans

    @property
    def nodes(self) -> Nodes:
        return self._nodes

    @nodes.setter
    def nodes(self, nodes: Nodes):
        self._nodes = nodes

    def buildTree(self, nodes: Nodes):
        """
        Build the priority BST from nodes.

        Uses a shallow copy (`Nodes(list(nodes))`) instead of `deepcopy` so
        sorting and slicing do not reorder the caller's list while keeping
        the exact same vertex object references (emulating C#'s `.ToList()`).
        """

        if len(nodes) == 0:
            return
        self.clear()
        self.count = len(nodes)
        self.nodes = nodes

        # orderedNodes = nodes.OrderBy(node= > node.Y).ToList();
        orderedNodes: Nodes = Nodes(list(nodes))
        orderedNodes.sort(key=self._nodeSortY)
        # var last = orderedNodes.Last();
        last: INode = orderedNodes[-1]
        rootNode: PriorityBSTNode = PriorityBSTNode(data=last)
        self._root = rootNode

        # orderedNodes.Remove(last);
        orderedNodes = cast(Nodes, orderedNodes[:-1])

        if len(orderedNodes) == 0:
            rootNode.border = rootNode.data.x
        else:
            orderedNodes.sort(key=self._nodeSortX)
            median: int = len(orderedNodes) // 2
            rootNode.border = orderedNodes[median].x

            # Where(x => x.X >= 0 && x.X <= _root.Border)
            # noinspection PyChainedComparisons
            subNodes1: Nodes = cast(Nodes, [node for node in orderedNodes if node.x >= 0 and node.x <= rootNode.border])
            self._buildSubTree(nodes=subNodes1, parent=rootNode, isLeft=True)

            # Where(x => x.X > _root.Border),
            subNodes2: Nodes = cast(Nodes, [node for node in orderedNodes if node.x > rootNode.border])
            self._buildSubTree(nodes=subNodes2, parent=rootNode, isLeft=False)

    def find(self, x: int = -1, y: int = -1, key: Any = None, node: Optional[INode] = None) -> Node:
        """
        My version of overloading from the original C# code

        Args:
            x:
            y:
            key:
            node:

        Returns:
        """
        if key is not None:
            return self._findByKey(key=key)
        elif node is not None:
            return self._findByNode(searchNode=node)
        else:
            assert x != -1 and y != -1, 'I do not know which method you want to call'
            return self._findByCoordinates(x=x, y=y)

    def intervalFind(self, x1: int, y1: int, x2: int, y2: int) -> Nodes:
        return self._intervalFind(x1=x1, y1=y1, x2=x2, y2=y2, bstNode=self._root)

    def contains(self, node: INode) -> bool:
        return node in self._nodes

    def insert(self, node: INode):
        """
        Insert node and rebuild the tree.

        Uses `toList: Nodes = Nodes(list(self._nodes))` — a shallow copy
        that duplicates only the outer list container while keeping the
        same vertex references, emulating C#'s `this.Nodes.ToList()`.
        Using `deepcopy` would detach tree vertices from `self._nodes`
        and break edge/shortest-path lookups.
        """
        self._nodes.append(node)
        #  this.BuildTree(this.Nodes.ToList());
        toList: Nodes = Nodes(list(self._nodes))
        self.buildTree(nodes=toList)

    def remove(self, node: Optional[INode]):
        """
        Remove node from the tree if present.

        Accepts Optional[INode] so callers passing a None result from find()
        are handled as a safe no-op, matching the original C# guard.
        """
        if node is None:
            return
        self._nodes.remove(node)
        # Pass a shallow copy because buildTree() calls self.clear(), which empties self._nodes.
        toList: Nodes = Nodes(list(self._nodes))
        self.buildTree(nodes=toList)

    def clear(self):
        self._count = 0
        self._root  = NO_PRIORITY_BST_NODE
        self._nodes.clear()

    def toList(self) -> Nodes:
        """
        Wonder if this should return a copy?

        Returns:

        """
        # return this.GetEnumerator().ToEnumerable().ToList()
        return self._nodes

    def _buildSubTree(self, nodes: Nodes, parent: PriorityBSTNode, isLeft: bool):
        """
        Recursively build a left or right subtree from nodes.

        The direct C# port assigned parent.left / parent.right and duplicated
        the border and recursion logic in separate if/else branches. Binding
        the new node to a local non-Optional `child` eliminates the duplicate
        branch and satisfies mypy/PyCharm without extra Optional checks.

        Uses a shallow copy (`Nodes(list(nodes))`) instead of `deepcopy` so
        the subtree stores the same vertex instances as `self._nodes`
        (emulating C#'s `.ToList()`).
        """
        if len(nodes) == 0:
            return

        nodes.sort(key=self._nodeSortY)
        orderedNodes: Nodes = Nodes(list(nodes))
        last:         INode = orderedNodes[-1]
        child: PriorityBSTNode = PriorityBSTNode(data=last, parent=parent)
        if isLeft is True:
            parent.left = child
        else:
            parent.right = child

        # orderedNodes.Remove(last);
        orderedNodes = cast(Nodes, orderedNodes[:-1])

        if len(orderedNodes) == 0:
            child.border = child.data.x
        else:
            # orderedNodes = orderedNodes.OrderBy(node => node.X).ToList();
            orderedNodes.sort(key=self._nodeSortX)
            median: int = len(orderedNodes) // 2
            child.border = orderedNodes[median].x
            # Where(x => x.X >= 0 && x.X <= child.Border)
            # noinspection PyChainedComparisons
            subNodesLeft: Nodes = cast(Nodes, [node for node in orderedNodes if node.x >= 0 and node.x <= child.border])
            self._buildSubTree(nodes=subNodesLeft, parent=child, isLeft=True)
            # Where(x => x.X > child.Border)
            subNodesRight: Nodes = cast(Nodes, [node for node in orderedNodes if node.x > child.border])
            self._buildSubTree(nodes=subNodesRight, parent=child, isLeft=False)

    def _nodeSortY(self, e: INode):
        return e.y

    def _nodeSortX(self, e: INode):
        return e.x

    def _findByCoordinates(self, x: int, y: int) -> Node:

        current: OptionalBSTNode = self._root
        while True:
            if current is None:
                return NO_NODE
            if current.data.x == x and current.data.y == y:
                return current.data
            if current.data.y < y:
                return NO_NODE
            if current.border >= x:
                current = current.left
            else:
                current = current.right

    def _findByKey(self, key: Any) -> Node:

        findList = [node for node in self._nodes if node.key == key]

        if len(findList) == 1:
            return findList[0]
        else:
            return NO_NODE

    def _findByNode(self, searchNode: INode) -> Node:

        findList = [node for node in self._nodes if node == searchNode]
        if len(findList) == 1:
            return findList[0]
        else:
            return NO_NODE

    # noinspection PyChainedComparisons
    def _intervalFind(self, x1: int, y1: int, x2: int, y2: int, bstNode: OptionalBSTNode) -> Nodes:

        nodes: Nodes = Nodes([])

        if bstNode is None:
            pass
        else:
            if bstNode.data.x >= x1 and bstNode.data.x <= x2 and bstNode.data.y >= y1 and bstNode.data.y <= y2:
                nodes.append(bstNode.data)

            if bstNode.left is not None and y1 <= bstNode.data.y and x1 <= bstNode.border:
                nodes.addRange(self._intervalFind(x1, y1, x2, y2, bstNode.left))

            if bstNode.right is not None and y1 <= bstNode.data.y and x2 > bstNode.border:
                nodes.addRange(self._intervalFind(x1, y1, x2, y2, bstNode.right))

        return nodes
