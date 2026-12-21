
from typing import Any
from typing import List
from typing import Generic
from typing import NewType
from typing import TypeVar

from abc import ABC
from abc import abstractmethod

from orthogonalrouting.graph.interfaces.INode import INode

N = TypeVar('N', bound=INode)


class IEdge(ABC, Generic[N]):
    """
    Abstract edge interface parameterized by its endpoint node type N.

    Read/write properties are invariant in mypy, so making IEdge generic
    allows subclasses such as Edge(IEdge[Node]) and
    GraphEdge(IEdge['GraphVertex']) to expose exact endpoint types without
    violating Liskov substitution or requiring casts at call sites.
    """

    @property
    @abstractmethod
    def key(self) -> Any:
        pass

    @property
    @abstractmethod
    def source(self) -> N:
        pass

    @source.setter
    @abstractmethod
    def source(self, value: N):
        pass

    @property
    @abstractmethod
    def destination(self) -> N:
        pass

    @destination.setter
    @abstractmethod
    def destination(self, value: N):
        pass

    @property
    @abstractmethod
    def weight(self) -> float:
        pass

    @weight.setter
    @abstractmethod
    def weight(self, value: float):
        pass


Edges = NewType('Edges', List[IEdge])

