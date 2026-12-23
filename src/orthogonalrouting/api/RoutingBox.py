
from typing import List
from typing import Generic
from typing import TypeVar
from typing import Optional

from orthogonalrouting.Common import NOT_SET_INT
from orthogonalrouting.models.IInput import IInput

T = TypeVar('T')


class RoutingBox(IInput, Generic[T]):
    """
    Generic rectangular box implementing IInput for orthogonal routing.

    Parameterized by tag type T so callers can attach strongly typed metadata
    (such as an integer ID, a shape-type string, or a domain shape object)
    without coupling this package to external UI or UML frameworks.
    """

    def __init__(
        self,
        x:      int = NOT_SET_INT,
        y:      int = NOT_SET_INT,
        width:  int = NOT_SET_INT,
        height: int = NOT_SET_INT,
        label:  str = '',
        tag:    Optional[T] = None,
    ):
        """
        Initialize a rectangular routing box.

        Args:
            x:      Left coordinate of the box.
            y:      Top coordinate of the box.
            width:  Width of the box in pixels.
            height: Height of the box in pixels.
            label:  Optional human-readable name for logging or display.
            tag:    Optional strongly typed metadata referencing a caller object or ID.
        """
        self._x:      int = x
        self._y:      int = y
        self._width:  int = width
        self._height: int = height
        self._label:  str = label
        self._tag:    Optional[T] = tag

    @property
    def x(self) -> int:
        return self._x

    @x.setter
    def x(self, value: int):
        self._x = value

    @property
    def y(self) -> int:
        return self._y

    @y.setter
    def y(self, value: int):
        self._y = value

    @property
    def right(self) -> int:
        return self._x + self._width

    @property
    def bottom(self) -> int:
        return self._y + self._height

    @property
    def width(self) -> int:
        return self._width

    @width.setter
    def width(self, value: int):
        self._width = value

    @property
    def height(self) -> int:
        return self._height

    @height.setter
    def height(self, value: int):
        self._height = value

    @property
    def label(self) -> str:
        return self._label

    @label.setter
    def label(self, value: str):
        self._label = value

    @property
    def tag(self) -> Optional[T]:
        return self._tag

    @tag.setter
    def tag(self, value: Optional[T]):
        self._tag = value

    def __str__(self) -> str:
        return (
            f'RoutingBox(x={self._x}, y={self._y}, '
            f'width={self._width}, height={self._height}, label={self._label!r})'
        )

    def __repr__(self) -> str:
        return self.__str__()


type RoutingBoxes = List[RoutingBox]
