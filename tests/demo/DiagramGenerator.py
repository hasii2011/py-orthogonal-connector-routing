
from typing import Optional

from logging import Logger
from logging import getLogger

from orthogonalrouting.models.AlgorithmResults import AlgorithmResults
from orthogonalrouting.models.logicModels.Connector import Connector
from tests.demo.DemoItem import DemoItem
from tests.demo.DemoItem import DemoItems
from tests.demo.DemoItem import demoItemsFactory


class DiagramGenerator:
    def __init__(self):
        self.logger: Logger = getLogger(__name__)

        self._demoItems:        DemoItems                  = demoItemsFactory()
        self._algorithmResults: Optional[AlgorithmResults] = None
        self._connector:        Optional[Connector]        = None

    @property
    def demoItems(self) -> DemoItems:
        return self._demoItems

    @property
    def algorithmResults(self) -> Optional[AlgorithmResults]:
        return self._algorithmResults

    @algorithmResults.setter
    def algorithmResults(self, value: Optional[AlgorithmResults]):
        self._algorithmResults = value

    @property
    def connector(self) -> Optional[Connector]:
        return self._connector

    @connector.setter
    def connector(self, value: Optional[Connector]):
        self._connector = value

    def generateDefaultItems(self):

        self._demoItems.clear()

        self._demoItems.append(DemoItem(x=50,  y=150, height=50,  width=130))
        self._demoItems.append(DemoItem(x=400, y=130, height=50,  width=130))
        self._demoItems.append(DemoItem(x=440, y=50,  height=50,  width=150))
        self._demoItems.append(DemoItem(x=420, y=270, height=50,  width=130))
        self._demoItems.append(DemoItem(x=270, y=110, height=150, width=50))
