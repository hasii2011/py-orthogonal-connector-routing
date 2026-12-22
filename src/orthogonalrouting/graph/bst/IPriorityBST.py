
from typing import Any
from typing import Optional
from typing import TYPE_CHECKING

from abc import ABC
from abc import abstractmethod

from orthogonalrouting.graph.Node import Node
from orthogonalrouting.graph.Nodes import Nodes
from orthogonalrouting.graph.interfaces.INode import INode

if TYPE_CHECKING:
    from orthogonalrouting.graph.bst.PriorityBST import PriorityBSTNode


class IPriorityBST(ABC):

    @property
    @abstractmethod
    def rootBSTNode(self) -> Optional['PriorityBSTNode']:
        pass

    @property
    @abstractmethod
    def root(self) -> INode:
        pass

    @property
    @abstractmethod
    def count(self) -> int:
        pass

    @property
    @abstractmethod
    def isEmpty(self) -> bool:
        pass

    @property
    @abstractmethod
    def nodes(self) -> Nodes:
        pass

    @nodes.setter
    @abstractmethod
    def nodes(self, nodes: Nodes):
        pass

    # IEnumerator<N> GetEnumerator();
    @abstractmethod
    def find(self, x: int = -1, y: int = -1, key: Any = None, node: Optional[INode] = None) -> Node:
        """
        Find the node at location, Node or by an associated key
        Args:
            x:
            y:
            key:
            node:
        """
        pass

    @abstractmethod
    def intervalFind(self, x1: int, y1: int, x2: int, y2: int) -> Nodes:
        pass

    @abstractmethod
    def contains(self, node: INode) -> bool:
        pass

    @abstractmethod
    def insert(self, node: INode):
        pass

    @abstractmethod
    def remove(self, node: Optional[INode]):
        """
        Remove node from the tree if present.

        Accepts Optional[INode] so callers passing a None result from find()
        are handled as a safe no-op, matching the original C# guard.
        """
        pass

    @abstractmethod
    def buildTree(self, nodes: Nodes):
        pass

    @abstractmethod
    def clear(self):
        pass

    @abstractmethod
    def toList(self) -> Nodes:
        pass
