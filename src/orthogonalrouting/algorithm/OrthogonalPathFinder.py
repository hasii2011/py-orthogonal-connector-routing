
from typing import cast
from typing import Dict
from typing import List
from typing import Tuple
from typing import NewType
from typing import Optional

from logging import Logger
from logging import getLogger

from dataclasses import dataclass

from orthogonalrouting.Common import FLOAT_MAX
from orthogonalrouting.Common import NOT_SET_INT

from orthogonalrouting.algorithm.CollisionDetection import CollisionDetection
from orthogonalrouting.algorithm.CollisionDetection import DetectedCollision
from orthogonalrouting.algorithm.CollisionDetection import DetectedCollisions
from orthogonalrouting.algorithm.CollisionDetection import detectedCollisionsFactory

from orthogonalrouting.algorithm.IOrthogonalPathFinder import IOrthogonalPathFinder

from orthogonalrouting.enumerations.ConnectorOrientation import ConnectorOrientation
from orthogonalrouting.enumerations.SearchAlgorithm import SearchAlgorithm
from orthogonalrouting.graph.Edge import Edge
from orthogonalrouting.graph.Graph import Graph
from orthogonalrouting.graph.Node import Node
from orthogonalrouting.graph.Nodes import Nodes
from orthogonalrouting.graph.interfaces.IEdge import Edges

from orthogonalrouting.models.AlgorithmResults import AlgorithmResults

from orthogonalrouting.models.Connection import Connection
from orthogonalrouting.models.Connection import Connections
from orthogonalrouting.models.Connection import connectionsFactory

from orthogonalrouting.models.IInput import IInput
from orthogonalrouting.models.IInput import InputList
from orthogonalrouting.models.Point import Point
from orthogonalrouting.models.Point import Points
from orthogonalrouting.models.Point import pointsFactory
from orthogonalrouting.models.ShortestGraphPath import ShortestGraphPath
from orthogonalrouting.models.internalModels.CollisionData import CollisionData
from orthogonalrouting.models.logicModels.Connector import Connector


@dataclass(slots=True, eq=True, frozen=True)
class YBottomValue:
    y:      int = NOT_SET_INT
    bottom: int = NOT_SET_INT


@dataclass(slots=True, eq=True, frozen=True)
class XRightValue:
    x:     int = NOT_SET_INT
    right: int = NOT_SET_INT


LeftCollision           = YBottomValue
RightCollision          = YBottomValue
VerticalMiddleCollision = YBottomValue
TopCollision            = XRightValue

XAxisItems = NewType('XAxisItems', Dict[YBottomValue, XRightValue])
YAxisItems = NewType('YAxisItems', Dict[XRightValue,  YBottomValue])

type LeftCollisions           = List[LeftCollision]
type RightCollisions          = List[RightCollision]
type VerticalMiddleCollisions = List[VerticalMiddleCollision]
type TopCollisions            = List[TopCollision]


class OrthogonalPathFinder(IOrthogonalPathFinder):

    def __init__(self):
        self.logger: Logger = getLogger(__name__)

        self._margin: int = 0

        self._graph:              Graph              = Graph()
        self._collisionDetection: CollisionDetection = CollisionDetection()
        self._connections:        Connections        = connectionsFactory()

    @property
    def margin(self) -> int:
        return self._margin

    @margin.setter
    def margin(self, value: int):
        self._margin = value

    def constructGraph(self, intersections: List[Point]):

        self._graph.clear()

        for p in intersections:
            intersection: Point = p
            edges: Connections = connectionsFactory()
            #  Find edges
            for c in self._connections:
                connection: Connection = c
                if self._isInsideLine(line=connection, x=intersection.x, y=intersection.y) is True:
                    edges.append(connection)
                # Every intersection has only two edges
                if len(edges) == 2:
                    break

            # Find possible neighbors
            possibleNeighbors: Points = pointsFactory()
            for c in edges:
                edge: Connection = c
                for pp in intersections:
                    point: Point = pp
                    if self._isInsideLine(line=edge, x=point.x, y=point.y) and intersection != point:
                        possibleNeighbors.append(point)

            #  Find nearest neighbors
            left:   Optional[Point] = None
            right:  Optional[Point] = None
            top:    Optional[Point] = None
            bottom: Optional[Point] = None
            for n in possibleNeighbors:
                neighbor: Point = n
                if neighbor.x < intersection.x and neighbor.y == intersection.y and (left is None or left.x < neighbor.x):
                    left = neighbor
                elif neighbor.x > intersection.x and neighbor.y == intersection.y and (right is None or right.x > neighbor.x):
                    right = neighbor
                elif neighbor.y < intersection.y and neighbor.x == intersection.x and (top is None or top.y < neighbor.y):
                    top = neighbor
                elif neighbor.y > intersection.y and neighbor.x == intersection.x and (bottom is None or bottom.y > neighbor.y):
                    bottom = neighbor

            # Add vertices and edges to the graph
            self._addNode(intersection)
            vertices: List[Optional[Point]] = [left, right, top, bottom]
            for vertex in vertices:
                if vertex is not None:
                    self._addNode(vertex)
                    self._addEdge(intersection, vertex)

    # noinspection PyChainedComparisons
    def createLeadLines(self, items: InputList, maxWidth: int, maxHeight: int) -> Connections:
        """
        Generate orthogonal horizontal and vertical lead lines around each item
        for use as the routing graph.

        For each item, emits three vertical lines (left edge, right edge, and
        horizontal median) and three horizontal lines (top edge, bottom edge,
        and vertical median), clipped against colliding items.
        """

        maxWidth  = maxWidth - self._margin     # TODO: Don't modify input parameters
        maxHeight = maxHeight - self._margin    # TODO: Don't modify input parameters
        xAxisItems: XAxisItems = XAxisItems({})
        yAxisItems: YAxisItems = YAxisItems({})
        # Create Horizontal & Vertical dictionaries
        for i in items:
            item: IInput = i
            yRange: YBottomValue = YBottomValue(y=item.y - self._margin, bottom=item.bottom + self._margin)
            xRange: XRightValue  = XRightValue(x=item.x - self._margin,  right=item.right + self._margin)

            if yRange not in xAxisItems.keys():
                xAxisItems[yRange] = xRange

            if xRange not in yAxisItems.keys():
                yAxisItems[xRange] = yRange

        self._connections = connectionsFactory()

        # Create lead lines
        for i in items:
            item = i
            # Vertical Lines

            leftCollisions:           LeftCollisions           = []
            rightCollisions:          RightCollisions          = []
            verticalMiddleCollisions: VerticalMiddleCollisions = []
            median = self._calculateMedian(a=item.x, b=item.right)

            for r in yAxisItems.keys():
                rangeValue: XRightValue = r
                if (item.x - self._margin) == rangeValue.x and (item.right + self._margin) == rangeValue.right:
                    continue

                # noinspection PyChainedComparisons
                if (item.x - self._margin) >= rangeValue.x and (item.x - self._margin) <= rangeValue.right:
                    leftCollisions.append(yAxisItems[rangeValue])

                # noinspection PyChainedComparisons
                if (item.right + self._margin) >= rangeValue.x and (item.right + self._margin) <= rangeValue.right:
                    rightCollisions.append(yAxisItems[rangeValue])

                # noinspection PyChainedComparisons
                if median >= rangeValue.x and median <= rangeValue.right:
                    verticalMiddleCollisions.append(yAxisItems[rangeValue])

            # Left vertical lead line along item.x - margin (full height, clipped by collisions)
            cData: CollisionData = CollisionData()

            cData.startPoint   = item.y - self._margin
            cData.startX       = item.x - self._margin
            cData.startY       = self._margin
            cData.endX         = item.x - self._margin
            cData.endY         = maxHeight
            cData.maximum      = maxHeight
            cData.isVertical   = True

            detectedCollisions:     DetectedCollisions = self._fromLeftCollisionsToDetectedCollisions(leftCollisions=leftCollisions)
            detectedLeftCollisions: Connections        = self._collisionDetection.detectCollision(detectedCollisions, cData)
            self._connections = Connections(self._connections + detectedLeftCollisions)

            # Right vertical lead line along item.right + margin (reuses cData bounds)
            cData.startX = cData.endX = item.right + self._margin

            detectedCollisions      = self._fromLeftCollisionsToDetectedCollisions(leftCollisions=rightCollisions)
            detectedRightCollisions: Connections = self._collisionDetection.detectCollision(detectedCollisions, cData)
            self._connections = Connections(self._connections + detectedRightCollisions)

            # Vertical middle lead line through the item's horizontal median (top/bottom stubs)
            vData: CollisionData = CollisionData()

            vData.startPoint   = item.y - self._margin
            vData.startX       = median
            vData.startY       = self._margin
            vData.endX         = median
            vData.endY         = item.y - self._margin
            vData.oppositeSide = item.bottom + self._margin
            vData.maximum      = maxHeight
            vData.isVertical   = True

            detectedCollisions = self._fromLeftCollisionsToDetectedCollisions(leftCollisions=verticalMiddleCollisions)
            detectedVerticalCollisions: Connections = self._collisionDetection.connectorPointsCollisionDetection(detectedCollisions, vData)
            self._connections = Connections(self._connections + detectedVerticalCollisions)
            # end of Vertical lines

            # Horizontal lines
            topCollisions:              TopCollisions = []
            bottomCollisions:           TopCollisions = []
            horizontalMiddleCollisions: TopCollisions = []

            median = self._calculateMedian(item.y, item.bottom)
            for rKey in xAxisItems.keys():
                yBottomValue: YBottomValue = rKey

                if (item.y - self._margin) == yBottomValue.y and (item.bottom + self._margin) == yBottomValue.bottom:
                    continue

                if (item.y - self._margin) >= yBottomValue.y and (item.y - self._margin) <= yBottomValue.bottom:
                    topCollisions.append(xAxisItems[yBottomValue])

                if (item.bottom + self._margin) >= yBottomValue.y and (item.bottom + self._margin) <= yBottomValue.bottom:
                    bottomCollisions.append(xAxisItems[yBottomValue])

                if median >= yBottomValue.y and median <= yBottomValue.bottom:
                    horizontalMiddleCollisions.append(xAxisItems[yBottomValue])

            dData: CollisionData = CollisionData()          # C# code reused data name, ugh

            dData.startPoint = item.x - self._margin
            dData.startX     = self._margin                 # Zero position
            dData.startY     = item.y - self._margin
            dData.endX       = maxWidth
            dData.endY       = item.y - self._margin
            dData.maximum    = maxWidth
            dData.isVertical = False

            detectedCollisions                 = self._fromTopCollisionsToDetectedCollisions(topCollisions)
            detectedTopCollisions: Connections = self._collisionDetection.detectCollision(detectedCollisions, dData)
            self._connections = Connections(self._connections + detectedTopCollisions)

            dData.startY = dData.endY = item.bottom + self._margin

            detectedCollisions                 = self._fromTopCollisionsToDetectedCollisions(bottomCollisions)
            detectedBottomCollisions: Connections = self._collisionDetection.detectCollision(detectedCollisions, dData)
            self._connections = Connections(self._connections + detectedBottomCollisions)

            eData: CollisionData = CollisionData()      # C# code reused data name, ugh

            eData.startPoint   = item.x - self._margin
            eData.startX       = self._margin                # Zero position
            eData.startY       = self._calculateMedian(item.y, item.bottom)
            eData.endX         = item.x - self._margin
            eData.endY         = self._calculateMedian(item.y, item.bottom)
            eData.oppositeSide = item.right + self._margin
            eData.maximum      = maxWidth
            eData.isVertical   = False

            # end of Horizontal lines

            detectedCollisions                        = self._fromTopCollisionsToDetectedCollisions(horizontalMiddleCollisions)
            detectedHorizontalCollisions: Connections = self._collisionDetection.connectorPointsCollisionDetection(detectedCollisions, eData)
            self._connections = Connections(self._connections + detectedHorizontalCollisions)

        return self._connections

    def orthogonalPath(self, items: InputList, maxWidth: int, maxHeight: int, searchAlgorithm: SearchAlgorithm, targetConnector: Connector) -> AlgorithmResults:

        connections:   Connections = self.createLeadLines(items, maxWidth, maxHeight)
        intersections: Points      = pointsFactory()

        for c in connections:
            conn: Connection = c
            for c2 in connections:
                conn2: Connection = c2
                if conn == conn2:
                    continue
                else:
                    intersection: Optional[Point] = self.findIntersection(lineA=conn, lineB=conn2)
                    if intersection is not None:
                        intersections.append(intersection)
        # this.ConstructGraph(intersections.OrderBy(x => x.X).ThenBy(y => y.Y));
        intersections.sort(key=lambda point: (point.x, point.y))
        self.constructGraph(intersections)
        shortestPath: ShortestGraphPath = self.calculatePathForConnector(targetConnector, searchAlgorithm)

        return AlgorithmResults(
            connections=connections,
            intersections=intersections,
            shortestPath=shortestPath
        )

    def findIntersection(self, lineA: Connection, lineB: Connection) -> Optional[Point]:

        A1: int = lineA.end.y - lineA.start.y
        B1: int = lineA.start.x - lineA.end.x
        C1: int = A1 * lineA.start.x + B1 * lineA.start.y

        A2: int = lineB.end.y - lineB.start.y
        B2: int = lineB.start.x - lineB.end.x
        C2: int = A2 * lineB.start.x + B2 * lineB.start.y

        determinant: int = A1 * B2 - A2 * B1
        if determinant == 0:
            return None

        x: int = (B2 * C1 - B1 * C2) // determinant
        y: int = (A1 * C2 - A2 * C1) // determinant

        # x,y can intersect outside the line since line is infinitely long;
        # so finally check if x, y is within both the line segments
        if self._isInsideLine(lineA, x, y) and self._isInsideLine(lineB, x, y):

            return Point(x, y)

        return None

    def shortestPath(self, startNode: Node, finishNode: Node, searchAlgorithm: SearchAlgorithm) -> ShortestGraphPath:
        """
        """
        assert searchAlgorithm == SearchAlgorithm.Dijkstra, 'Only support Dijkstra'

        nodeEdges: Tuple[Nodes, Edges] = self._graph.shortestPath(algorithm=searchAlgorithm, startNode=startNode, finishNode=finishNode)

        return ShortestGraphPath(pathNodes=nodeEdges[0], pathEdges=nodeEdges[1])

    # def getShortestGraphPathInternal(self, startNode: INode, finishNode: INode, searchAlgorithm: SearchAlgorithm) -> ShortestGraphPath:
    #     return ShortestGraphPath()  # TODO  When we support the Astra algorithm

    def calculatePathForConnector(self, targetConnector: Connector, searchAlgorithm: SearchAlgorithm) -> ShortestGraphPath:
        """
        Calculate and store the orthogonal route on targetConnector.

        When margin > 0, the routing grid stands off from each box edge by
        margin pixels, so Dijkstra's path starts and ends on the margin lines
        rather than on the box edges:

            margin line (x=35)   Item 0 (left edge x=50)
                    |            +--------------+
                    |<-- 15px -->|              |
                    +------------+   Item 0     |
                         stub    +--------------+

        Short stub segments are added at both ends to bridge that gap so the
        rendered path attaches cleanly to each box instead of floating.

        Args:
            targetConnector:
            searchAlgorithm:

        Returns:

        """
        sourceNode:      Node = targetConnector.sourceNode()
        destinationNode: Node = targetConnector.destinationNode()

        routedSource:      Node = self._offsetNodeForMargin(node=sourceNode,      orientation=targetConnector.sourceOrientation)
        routedDestination: Node = self._offsetNodeForMargin(node=destinationNode, orientation=targetConnector.destinationOrientation)

        shortestPath: ShortestGraphPath = self.shortestPath(routedSource, routedDestination, searchAlgorithm)

        if self._margin > 0 and len(shortestPath.pathEdges) > 0:
            targetConnector.connectorPath.append(Connection(sourceNode.position, routedSource.position))

        for pEdge in shortestPath.pathEdges:
            pathEdge: Edge = cast(Edge, pEdge)
            connection: Connection = Connection(pathEdge.source.position, pathEdge.destination.position)
            targetConnector.connectorPath.append(connection)

        if self._margin > 0 and len(shortestPath.pathEdges) > 0:
            targetConnector.connectorPath.append(Connection(routedDestination.position, destinationNode.position))

        return ShortestGraphPath()

    def calculateOrientation(self, item: IInput, relativeCoordinates: Point) -> ConnectorOrientation:

        def indexOf(pointToCheck: Point) -> int:

            returnIndex: int = 0
            for x in range(len(coordinates)):
                if pointToCheck == coordinates[x]:
                    returnIndex = x
                    break
            return returnIndex

        coordinates: Points = Points([
            Point(0,               item.height // 2),   # LEFT
            Point(item.width // 2, 0),                  # TOP
            Point(item.width,      item.height // 2),   # RIGHT
            Point(item.width // 2, item.height)         # BOTTOM
        ]
        )

        closestPoint:           Point = Point()
        closestDistanceSquared: float = FLOAT_MAX
        for p in coordinates:
            point: Point = p
            distanceSquared: float = pow(point.x - relativeCoordinates.x, 2) + pow(point.y - relativeCoordinates.y, 2)
            if distanceSquared < closestDistanceSquared:
                closestDistanceSquared = distanceSquared
                closestPoint = point

        # return (ConnectorOrientation)Enum.Parse(typeof(ConnectorOrientation), orientation.ToString());
        indexOfPoint: int = indexOf(closestPoint)

        orientation: ConnectorOrientation = ConnectorOrientation(indexOfPoint)

        return orientation

    def _addNode(self, data: Point):
        """

        Args:
            data:
        """
        node: Node = Node(data.x, data.y)
        if self._graph.find(x=data.x, y=data.y) is None:
            self._graph.addNode(node)

    def _addEdge(self, sourcePoint: Point, destinationPoint: Point):

        source:      Optional[Node] = self._graph.find(x=sourcePoint.x,      y=sourcePoint.y)
        destination: Optional[Node] = self._graph.find(x=destinationPoint.x, y=destinationPoint.y)
        assert source is not None
        assert destination is not None

        edge: Edge = Edge()
        edge.source      = source
        edge.destination = destination
        edge.weight      = self._distance(source=Point(x=sourcePoint.x, y=sourcePoint.y),
                                          target=Point(x=destinationPoint.x, y=destinationPoint.y)
                                          )
        self._graph.addEdge(firstNode=source, secondNode=destination, edge=edge)

    def _isInsideLine(self, line: Connection, x: int, y: int) -> bool:
        """
            return (x >= line.Start.X && x <= line.End.X || x >= line.End.X && x <= line.Start.X) &&
                   (y >= line.Start.Y && y <= line.End.Y || y >= line.End.Y && y <= line.Start.Y);

        Args:
            line:
            x:
            y:

        Returns:
        """
        return (line.start.x <= x <= line.end.x or line.end.x <= x <= line.start.x) and (line.start.y <= y <= line.end.y or line.end.y <= y <= line.start.y)

    def _distance(self, source: Point, target: Point) -> float:
        return pow(target.x - source.x, 2) + pow(target.y - source.y, 2)

    def _calculateMedian(self, a: int, b: int) -> int:

        return (a + b) // 2

    def _fromLeftCollisionsToDetectedCollisions(self, leftCollisions: LeftCollisions) -> DetectedCollisions:

        detectedCollisions: DetectedCollisions = detectedCollisionsFactory()

        for left in leftCollisions:
            leftCollision: LeftCollision = left
            detectedCollision: DetectedCollision = DetectedCollision(a=leftCollision.y, b=leftCollision.bottom)
            detectedCollisions.append(detectedCollision)

        return detectedCollisions

    def _offsetNodeForMargin(self, node: Node, orientation: ConnectorOrientation) -> Node:
        """
        Return the corresponding node on the margin-offset lead line for the
        given connector orientation.

        Args:
            node:        Connector anchor point on the item edge.
            orientation: Side of the item the connector attaches to.

        Returns: A Node shifted outward by self._margin.
        """
        if self._margin == 0:
            return node

        if orientation == ConnectorOrientation.LEFT:
            return Node(x=node.x - self._margin, y=node.y)
        elif orientation == ConnectorOrientation.RIGHT:
            return Node(x=node.x + self._margin, y=node.y)
        elif orientation == ConnectorOrientation.TOP:
            return Node(x=node.x, y=node.y - self._margin)
        else:
            return Node(x=node.x, y=node.y + self._margin)

    def _fromTopCollisionsToDetectedCollisions(self, topCollisions: TopCollisions) -> DetectedCollisions:

        detectedCollisions: DetectedCollisions = detectedCollisionsFactory()
        for top in topCollisions:
            topCollision: TopCollision = top
            detectedCollision: DetectedCollision = DetectedCollision(a=topCollision.x, b=topCollision.right)
            detectedCollisions.append(detectedCollision)

        return detectedCollisions
