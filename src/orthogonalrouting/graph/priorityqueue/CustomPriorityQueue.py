
from typing import Any
from typing import Dict
from typing import Callable

type PriorityComparator = Callable[[Any, Any], bool]


class CustomPriorityQueue:
    """
    Originally from:
        https://github.com/denizetkar/priority-queue
    """
    def __init__(self, arr=None, hasHigherPriority: PriorityComparator = lambda x, y: x[0] < y[0], id_of=lambda x: x[1], ):

        if arr is None:
            arr = []

        self._heap = arr
        self.hasHigherPriority: PriorityComparator = hasHigherPriority
        self.id_of = id_of
        self._elementIndices: Dict[Any, int] = {}

        for i, elem in enumerate(self):     # type: ignore
            self._addElementIndex(elem=elem, idx=i)

        self._heapify()

    def put(self, elem):
        self._append(elem)
        self._bubbleUp(len(self) - 1)

    def pop(self):
        if len(self) == 0:
            return None
        self._swapElements(0, len(self) - 1)
        elem = self._removeLast()
        self._bubbleDown(0)
        return elem

    def remove(self, elem_id):
        idx = self._getElementIndices(elem_id=elem_id)
        if idx is None:
            return None

        last_idx = len(self) - 1
        last_elem = self[last_idx]
        self._swapElements(idx, last_idx)
        elem = self._removeLast()
        if self.hasHigherPriority(last_elem, elem):
            self._bubbleUp(idx)
        elif self.hasHigherPriority(elem, last_elem):
            self._bubbleDown(idx)

        return elem

    def updateElement(self, elem_id, new_elem):
        idx = self._getElementIndices(elem_id=elem_id)
        if idx is None:
            return

        elem = self._heap[idx]
        self._heap[idx] = new_elem
        self._removeElementIndex(elementId=elem_id)
        self._addElementIndex(elem=new_elem, idx=idx)
        if self.hasHigherPriority(new_elem, elem):
            self._bubbleUp(idx)
        elif self.hasHigherPriority(elem, new_elem):
            self._bubbleDown(idx)

    @classmethod
    def leftChildIndex(cls, i):
        return 2 * i + 1

    @staticmethod
    def rightChildIndex(i):
        return 2 * i + 2

    @staticmethod
    def parentIndex(i):
        return (i - 1) // 2

    def _getElementIndices(self, elem=None, elem_id=None):
        if elem is not None:
            elem_id = self.id_of(elem)
        return self._elementIndices.get(elem_id, None)

    def _addElementIndex(self, idx, elem=None, elementId=None):
        if elem is not None:
            elementId = self.id_of(elem)
        assert self._getElementIndices(elem_id=elementId) is None, '`elem` must not exist'
        self._elementIndices[elementId] = idx

    def _removeElementIndex(self, elem=None, elementId=None):
        if elem is not None:
            elementId = self.id_of(elem)
        self._elementIndices.pop(elementId, None)

    def _swapElements(self, i, j):

        elem1, elem2 = self[i], self[j]
        self._heap[i], self._heap[j] = elem2, elem1
        self._removeElementIndex(elem=elem1)
        self._addElementIndex(elem=elem1, idx=j)
        self._removeElementIndex(elem=elem2)
        self._addElementIndex(elem=elem2, idx=i)

    def _bubbleUp(self, i):
        while True:
            if i == 0:
                return
            parent_idx = self.parentIndex(i)
            if not self.hasHigherPriority(self[i], self[parent_idx]):
                return
            self._swapElements(parent_idx, i)
            i = parent_idx

    def _bubbleDown(self, i):
        while True:
            left_child_idx = CustomPriorityQueue.leftChildIndex(i)
            right_child_idx = self.rightChildIndex(i)
            if left_child_idx >= len(self):
                return
            prio_idx = left_child_idx
            if right_child_idx < len(self):
                if self.hasHigherPriority(self[right_child_idx], self[prio_idx]):
                    prio_idx = right_child_idx

            if not self.hasHigherPriority(self[prio_idx], self[i]):
                return

            self._swapElements(i, prio_idx)
            i = prio_idx

    def _heapify(self):
        if len(self) == 0:
            return
        max_idx = self.parentIndex(len(self) - 1)
        for idx in range(max_idx, -1, -1):
            self._bubbleDown(idx)

    def _append(self, elem):
        self._addElementIndex(elem=elem, idx=len(self))
        self._heap.append(elem)

    def _removeLast(self):
        last_idx = len(self) - 1
        elem = self._heap.pop(last_idx)
        self._removeElementIndex(elem=elem)
        return elem

    def __len__(self):
        return len(self._heap)

    def __getitem__(self, i):
        return self._heap[i]

    def __repr__(self) -> str:
        return repr(self._heap)
