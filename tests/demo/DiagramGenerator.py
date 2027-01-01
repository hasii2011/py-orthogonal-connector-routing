
from typing import Optional

from logging import Logger
from logging import getLogger

from orthogonalrouting import RoutingBox
from orthogonalrouting import RoutingBoxes
from orthogonalrouting import RoutingResult


class DiagramGenerator:
    """
    Holds the demo boxes and the latest RoutingResult for painting.
    """

    def __init__(self):
        self.logger: Logger = getLogger(__name__)

        self._demoItems:     RoutingBoxes = []
        self._routingResult: Optional[RoutingResult] = None

    @property
    def demoItems(self) -> RoutingBoxes:
        return self._demoItems

    @property
    def routingResult(self) -> Optional[RoutingResult]:
        return self._routingResult

    @routingResult.setter
    def routingResult(self, value: Optional[RoutingResult]):
        self._routingResult = value

    def generateDefaultItems(self):
        """
        Reset the demo scene with five default RoutingBox items.
        """
        self._demoItems.clear()
        self._routingResult = None

        self._demoItems.append(RoutingBox(x=50,  y=150, height=50,  width=130, label='Item 0'))
        self._demoItems.append(RoutingBox(x=400, y=130, height=50,  width=130, label='Item 1'))
        self._demoItems.append(RoutingBox(x=440, y=50,  height=50,  width=150, label='Item 2'))
        self._demoItems.append(RoutingBox(x=420, y=270, height=50,  width=130, label='Item 3'))
        self._demoItems.append(RoutingBox(x=270, y=110, height=150, width=50,  label='Item 4'))
