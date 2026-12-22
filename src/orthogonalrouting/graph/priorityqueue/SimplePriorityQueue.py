
from typing import Any
from typing import Dict
from typing import NewType
from typing import Optional

from logging import Logger
from logging import getLogger

from dataclasses import dataclass

from queue import PriorityQueue
from typing import cast

from nanoid import generate

from orthogonalrouting.Common import NOT_SET_INT
from orthogonalrouting.Common import NOT_SET_SENTINEL

from orthogonalrouting.graph.priorityqueue.IPriorityQueue import T
from orthogonalrouting.graph.priorityqueue.IPriorityQueue import IPriorityQueue
from orthogonalrouting.graph.priorityqueue.InvalidOperationException import InvalidOperationException


@dataclass(kw_only=True, slots=True, order=True)
class HeapNode:
    id:              str
    data:            Any = NOT_SET_SENTINEL
    priority:        int = NOT_SET_INT


HeapNodeCache = NewType('HeapNodeCache', Dict[Any, HeapNode])

QueueTuple = NewType('QueueTuple', tuple[int, Any])


class SimplePriorityQueue(IPriorityQueue[T]):
    """
    Wrap Python's priority queue;  It is a minheap

    IPriorityQueue[T] forwards the generic item type T from IPriorityQueue,
    allowing dequeue and peek to return Optional[T] cleanly without
    type-var ignores or casts.
    """

    def __init__(self, maxHeap: bool = False):
        """

        Args:
            maxHeap:  Set this to true to get a maxheap
        """

        self.logger: Logger = getLogger(__name__)

        self._priorityQueue: PriorityQueue = cast(PriorityQueue, None)
        self._cache:         HeapNodeCache = cast(HeapNodeCache, None)

        self._isMaxHeap: bool = maxHeap

        self._initialize()

    @property
    def isEmpty(self) -> bool:
        return self._priorityQueue.empty()

    @property
    def count(self) -> int:
        return self._priorityQueue.qsize()

    def enqueue(self, data: T, priority: int):
        if data is None:
            return

        if data in self._cache.keys():
            raise InvalidOperationException(f'Data is already enqueue`d {data}')

        nodeId: str = generate(size=8)
        heapNode: HeapNode = HeapNode(id=nodeId, data=data, priority=priority)
        # self._nodeIdCounter += 1

        # self.logger.info(f'New heap node: {heapNode}')
        self._cache[data]      = heapNode
        # Make it  maxheap !!Note the inverted priority
        if self._isMaxHeap is True:
            priority = -priority
        queueTuple: QueueTuple = QueueTuple((priority, heapNode))
        self._priorityQueue.put_nowait(queueTuple)

    def dequeue(self) -> Optional[T]:

        if self._priorityQueue.empty() is True:
            return None

        queueTuple: QueueTuple = self._priorityQueue.get_nowait()
        heapNode:   HeapNode   = queueTuple[1]
        data: T = heapNode.data

        del self._cache[data]

        return data

    def updatePriority(self, node: T, newPriority: int):
        """
        Update is essentially a very expensive operation.  Given that I am a facade on top
        of a Python built-in that does not support his operation, I am going to use a
        brute-force mechanism where I rebuild the entire AST.

        Args:
            node:
            newPriority:

        """
        self._priorityQueue = PriorityQueue()
        items = self._cache.keys()
        for data in items:
            heapNode: HeapNode = self._cache[data]

            if data == node:
                # Make it  maxheap !!Note the inverted priority
                if self._isMaxHeap is True:
                    newPriority = -newPriority

                heapNode.priority  = newPriority
                queueTuple: QueueTuple = QueueTuple((newPriority, heapNode))
            else:
                queueTuple = QueueTuple((heapNode.priority, heapNode))

            self._priorityQueue.put_nowait(queueTuple)

    def contains(self, data: T) -> bool:
        return data in self._cache.keys()

    def peek(self) -> Optional[T]:
        """
        This is only safe in single-threaded programs.  Also, I have only validated this
        on Python 3.11.7

        See: https://stackoverflow.com/questions/9287919/can-i-get-an-item-from-a-priorityqueue-without-removing-it-yet

        Returns:  Highest priority item w/o removing it
        """
        queueTuple: QueueTuple = self._priorityQueue.queue[0]
        heapNode:   HeapNode   = queueTuple[1]
        return heapNode.data

    def clear(self):
        self._initialize()

    def _initialize(self):
        self._priorityQueue = PriorityQueue()
        self._cache         = HeapNodeCache({})
        self._nodeIdCounter = 0
