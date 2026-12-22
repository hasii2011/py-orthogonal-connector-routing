
from typing import Generic
from typing import TypeVar
from typing import Optional


from abc import ABC
from abc import abstractmethod


T = TypeVar('T')


class IPriorityQueue(ABC, Generic[T]):
    """
    Abstract priority queue interface parameterized by item type T.

    Making IPriorityQueue generic allows dequeue and peek to return
    Optional[T] cleanly without type-var ignores or casts.
    """

    @property
    @abstractmethod
    def isEmpty(self) -> bool:
        pass

    @property
    @abstractmethod
    def count(self) -> int:
        pass

    @abstractmethod
    def enqueue(self, data: T, priority: int):
        pass

    @abstractmethod
    def dequeue(self) -> Optional[T]:
        pass

    @abstractmethod
    def updatePriority(self, node: T, newPriority: int):
        pass

    @abstractmethod
    def contains(self, data: T) -> bool:
        pass

    @abstractmethod
    def peek(self) -> Optional[T]:
        pass

    @abstractmethod
    def clear(self):
        pass
