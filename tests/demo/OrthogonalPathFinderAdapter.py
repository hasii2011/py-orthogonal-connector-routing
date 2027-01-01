
from logging import Logger
from logging import getLogger

from orthogonalrouting import DEFAULT_MARGIN
from orthogonalrouting import RoutingBoxes
from orthogonalrouting import RoutingResult
from orthogonalrouting import RoutingRequest
from orthogonalrouting import SearchAlgorithm
from orthogonalrouting import OrthogonalRouter
from orthogonalrouting import ConnectorEndpoint
from orthogonalrouting import ConnectorOrientation

from tests.demo.DiagramGenerator import DiagramGenerator

DEMO_MAX_WIDTH: int = 800
DEMO_MAX_HEIGHT: int = 450


class OrthogonalPathFinderAdapter:
    """
    Runs the demo routing scenario via the public OrthogonalRouter facade.
    """

    def __init__(self, diagramGenerator: DiagramGenerator):
        self.logger: Logger = getLogger(__name__)

        self._diagramGenerator: DiagramGenerator = diagramGenerator
        self._router:           OrthogonalRouter = OrthogonalRouter()

    def runDefaultDemo(self):
        """
        Populate the default demo boxes and compute the routed path.
        """
        self._diagramGenerator.generateDefaultItems()

        demoItems: RoutingBoxes = self._diagramGenerator.demoItems
        request: RoutingRequest = RoutingRequest(
            items=demoItems,
            source=ConnectorEndpoint(item=demoItems[0], orientation=ConnectorOrientation.LEFT),
            destination=ConnectorEndpoint(item=demoItems[3], orientation=ConnectorOrientation.RIGHT),
            maxWidth=DEMO_MAX_WIDTH,
            maxHeight=DEMO_MAX_HEIGHT,
            margin=DEFAULT_MARGIN,
            searchAlgorithm=SearchAlgorithm.Dijkstra,
            simplify=True,
        )

        result: RoutingResult = self._router.route(request=request)
        self._diagramGenerator.routingResult = result

        self.logger.info(f'{result.leadLines=}')
        self.logger.info(f'{result.intersections=}')
        self.logger.info(f'{result.waypoints=}')
