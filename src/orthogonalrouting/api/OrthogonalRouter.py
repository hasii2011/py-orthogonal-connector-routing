
from typing import Optional
from typing import Sequence

from logging import Logger
from logging import getLogger

from orthogonalrouting.algorithm.OrthogonalPathFinder import OrthogonalPathFinder
from orthogonalrouting.enumerations.SearchAlgorithm import SearchAlgorithm
from orthogonalrouting.enumerations.ConnectorOrientation import ConnectorOrientation

from orthogonalrouting.graph.Node import Node
from orthogonalrouting.models.IInput import IInput
from orthogonalrouting.models.IInput import InputList
from orthogonalrouting.models.Point import Point
from orthogonalrouting.models.Point import Points
from orthogonalrouting.models.Point import pointsFactory
from orthogonalrouting.models.Connection import Connection
from orthogonalrouting.models.Connection import Connections
from orthogonalrouting.models.Connection import connectionsFactory
from orthogonalrouting.models.ShortestGraphPath import ShortestGraphPath
from orthogonalrouting.models.logicModels.Connector import Connector
from orthogonalrouting.models.logicModels.Connector import ConnectorPath
from orthogonalrouting.models.logicModels.Connector import connectorPathFactory

from orthogonalrouting.api.RoutingTypes import DEFAULT_MARGIN
from orthogonalrouting.api.RoutingTypes import ConnectorEndpoint
from orthogonalrouting.api.RoutingTypes import RoutingRequest
from orthogonalrouting.api.RoutingTypes import RoutingResult


class OrthogonalRouter:
    """
    Public facade for orthogonal connector routing over generic IInput boxes.

    Use route() for a single request, or call prepare() once followed by
    multiple routeConnector() calls to reuse the routing graph across many
    connectors in the same diagram.
    """

    def __init__(self):
        self.logger: Logger = getLogger(__name__)
        self._pathFinder: OrthogonalPathFinder = OrthogonalPathFinder()
        self._leadLines: Connections = connectionsFactory()
        self._intersections: Points = pointsFactory()
        self._isPrepared: bool = False

    @property
    def margin(self) -> int:
        return self._pathFinder.margin

    @property
    def leadLines(self) -> Connections:
        return self._leadLines

    @property
    def intersections(self) -> Points:
        return self._intersections

    @property
    def isPrepared(self) -> bool:
        return self._isPrepared

    def route(self, request: RoutingRequest) -> RoutingResult:
        """
        Prepare the routing graph from request and route the single connector.

        Args:
            request: Routing parameters including items, endpoints, and bounds.

        Returns:
            RoutingResult containing ordered waypoints, segments, and overlays.
        """
        self.prepare(
            items=request.items,
            maxWidth=request.maxWidth,
            maxHeight=request.maxHeight,
            margin=request.margin,
        )
        return self.routeConnector(
            source=request.source,
            destination=request.destination,
            searchAlgorithm=request.searchAlgorithm,
            simplify=request.simplify,
        )

    def prepare(
        self,
        items: Sequence[IInput],
        maxWidth: int,
        maxHeight: int,
        margin: int = DEFAULT_MARGIN,
    ):
        """
        Generate lead lines, compute intersections, and build the routing graph.

        Args:
            items:     Obstacle boxes on the diagram, including endpoints.
            maxWidth:  Maximum canvas width for generated lead lines.
            maxHeight: Maximum canvas height for generated lead lines.
            margin:    Stand-off distance between box edges and lead lines.
        """
        self._pathFinder.margin = margin
        inputList: InputList = InputList(list(items))
        self._leadLines = self._pathFinder.createLeadLines(
            items=inputList,
            maxWidth=maxWidth,
            maxHeight=maxHeight,
        )
        self._intersections = self._findAllIntersections(connections=self._leadLines)
        self._pathFinder.constructGraph(self._intersections)
        self._isPrepared = True

    def routeConnector(
        self,
        source: ConnectorEndpoint,
        destination: ConnectorEndpoint,
        searchAlgorithm: SearchAlgorithm = SearchAlgorithm.Dijkstra,
        simplify: bool = True,
    ) -> RoutingResult:
        """
        Route a connector between source and destination on the prepared graph.

        Args:
            source:          Source box and attachment side.
            destination:     Destination box and attachment side.
            searchAlgorithm: Shortest-path algorithm to run.
            simplify:        Collapse collinear intermediate waypoints when True.

        Returns:
            RoutingResult with ordered waypoints and segments, or empty
            waypoints/segments when no path is found.
        """
        if self._isPrepared is False:
            raise RuntimeError('Call prepare() before routeConnector()')

        if len(self._intersections) == 0:
            return RoutingResult(
                leadLines=self._leadLines,
                intersections=self._intersections,
            )

        connector: Connector = Connector(
            source=source.item,
            destination=destination.item,
            sourceOrientation=source.orientation,
            destinationOrientation=destination.orientation,
        )
        sourceNode: Optional[Node] = connector.sourceNode()
        destinationNode: Optional[Node] = connector.destinationNode()
        if sourceNode is None or destinationNode is None:
            return RoutingResult(
                leadLines=self._leadLines,
                intersections=self._intersections,
            )

        routedSource: Node = self._offsetNodeForMargin(
            node=sourceNode,
            orientation=source.orientation,
        )
        routedDestination: Node = self._offsetNodeForMargin(
            node=destinationNode,
            orientation=destination.orientation,
        )
        shortestGraphPath: ShortestGraphPath = self._pathFinder.shortestPath(
            startNode=routedSource,
            finishNode=routedDestination,
            searchAlgorithm=searchAlgorithm,
        )

        # DijkstraAlgorithm always appends startNode even when unreachable.
        if len(shortestGraphPath.pathEdges) == 0 and routedSource != routedDestination:
            return RoutingResult(
                leadLines=self._leadLines,
                intersections=self._intersections,
            )

        waypoints: Points = self._buildWaypoints(
            shortestGraphPath=shortestGraphPath,
            sourceAnchor=sourceNode.position,
            destinationAnchor=destinationNode.position,
            simplify=simplify,
        )
        segments: ConnectorPath = self._waypointsToSegments(waypoints=waypoints)
        return RoutingResult(
            waypoints=waypoints,
            segments=segments,
            leadLines=self._leadLines,
            intersections=self._intersections,
        )

    def calculateOrientation(self, item: IInput, relativePoint: Point) -> ConnectorOrientation:
        """
        Determine the closest attachment side on item for a relative point.

        Args:
            item:          Box whose sides are evaluated.
            relativePoint: Coordinates relative to item's top-left corner.

        Returns:
            Nearest ConnectorOrientation side.
        """
        return self._pathFinder.calculateOrientation(
            item=item,
            relativeCoordinates=relativePoint,
        )

    def _findAllIntersections(self, connections: Connections) -> Points:
        """
        Find and sort all pairwise intersections among orthogonal lead lines.
        """
        intersections: Points = pointsFactory()
        for connA in connections:
            for connB in connections:
                if connA == connB:
                    continue
                intersection: Optional[Point] = self._pathFinder.findIntersection(
                    lineA=connA,
                    lineB=connB,
                )
                if intersection is not None:
                    intersections.append(intersection)

        intersections.sort(key=lambda point: (point.x, point.y))
        return intersections

    def _offsetNodeForMargin(self, node: Node, orientation: ConnectorOrientation) -> Node:
        """
        Shift a box-edge anchor outward by the configured margin distance.
        """
        margin: int = self._pathFinder.margin
        if margin == 0:
            return node

        if orientation == ConnectorOrientation.LEFT:
            return Node(x=node.x - margin, y=node.y)
        elif orientation == ConnectorOrientation.RIGHT:
            return Node(x=node.x + margin, y=node.y)
        elif orientation == ConnectorOrientation.TOP:
            return Node(x=node.x, y=node.y - margin)
        else:
            return Node(x=node.x, y=node.y + margin)

    def _buildWaypoints(
        self,
        shortestGraphPath: ShortestGraphPath,
        sourceAnchor: Point,
        destinationAnchor: Point,
        simplify: bool,
    ) -> Points:
        """
        Build ordered source-to-destination waypoints including margin stubs.
        """
        rawWaypoints: Points = pointsFactory()
        for node in shortestGraphPath.pathNodes:
            rawWaypoints.append(node.position)

        if len(rawWaypoints) == 0:
            return rawWaypoints

        if self._pathFinder.margin > 0:
            if rawWaypoints[0] != sourceAnchor:
                rawWaypoints.insert(0, sourceAnchor)
            if rawWaypoints[-1] != destinationAnchor:
                rawWaypoints.append(destinationAnchor)

        if simplify is True:
            return self._simplifyWaypoints(waypoints=rawWaypoints)
        else:
            return rawWaypoints

    def _simplifyWaypoints(self, waypoints: Points) -> Points:
        """
        Collapse redundant collinear intermediate points along straight runs.
        """
        if len(waypoints) <= 2:
            return waypoints

        simplified: Points = pointsFactory()
        simplified.append(waypoints[0])
        for idx in range(1, len(waypoints) - 1):
            previous: Point = simplified[-1]
            current: Point = waypoints[idx]
            nextPoint: Point = waypoints[idx + 1]
            sameX: bool = previous.x == current.x and current.x == nextPoint.x
            sameY: bool = previous.y == current.y and current.y == nextPoint.y
            if sameX is False and sameY is False:
                simplified.append(current)

        simplified.append(waypoints[-1])
        return simplified

    def _waypointsToSegments(self, waypoints: Points) -> ConnectorPath:
        """
        Convert consecutive ordered waypoints into Connection segments.
        """
        segments: ConnectorPath = connectorPathFactory()
        for idx in range(len(waypoints) - 1):
            segment: Connection = Connection(
                start=waypoints[idx],
                end=waypoints[idx + 1],
            )
            segments.append(segment)
        return segments
