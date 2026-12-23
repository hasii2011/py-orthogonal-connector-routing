
from unittest import TestSuite
from unittest import defaultTestLoader
from unittest import main as unitTestMain

from codeallybasic.UnitTestBase import UnitTestBase

from orthogonalrouting import Point
from orthogonalrouting import Points
from orthogonalrouting import RoutingBox
from orthogonalrouting import RoutingBoxes
from orthogonalrouting import RoutingResult
from orthogonalrouting import DEFAULT_MARGIN
from orthogonalrouting import RoutingRequest
from orthogonalrouting import SearchAlgorithm
from orthogonalrouting import OrthogonalRouter
from orthogonalrouting import ConnectorEndpoint
from orthogonalrouting import ConnectorOrientation

TEST_MAX_WIDTH: int = 800
TEST_MAX_HEIGHT: int = 450


class TestOrthogonalRouter(UnitTestBase):
    """
    Unit tests for the public OrthogonalRouter facade and API types.
    """

    def setUp(self):
        super().setUp()
        self._router: OrthogonalRouter = OrthogonalRouter()

    def testRouteDefaultDemoSimplified(self):
        boxes: RoutingBoxes = self._makeDefaultBoxes()
        request: RoutingRequest = RoutingRequest(
            items=boxes,
            source=ConnectorEndpoint(item=boxes[0], orientation=ConnectorOrientation.LEFT),
            destination=ConnectorEndpoint(item=boxes[3], orientation=ConnectorOrientation.RIGHT),
            maxWidth=TEST_MAX_WIDTH,
            maxHeight=TEST_MAX_HEIGHT,
            margin=DEFAULT_MARGIN,
            searchAlgorithm=SearchAlgorithm.Dijkstra,
            simplify=True,
        )

        result: RoutingResult = self._router.route(request=request)

        self._assertValidOrthogonalPath(
            result=result,
            expectedStart=Point(x=50, y=175),
            expectedEnd=Point(x=550, y=295),
        )
        self._assertNoCollinearWaypoints(waypoints=result.waypoints)
        self.assertGreater(len(result.leadLines), 0, 'Expected generated lead lines')
        self.assertGreater(len(result.intersections), 0, 'Expected lead-line intersections')

    def testRouteDefaultDemoUnsimplified(self):
        boxes: RoutingBoxes = self._makeDefaultBoxes()
        simplifiedRequest: RoutingRequest = RoutingRequest(
            items=boxes,
            source=ConnectorEndpoint(item=boxes[0], orientation=ConnectorOrientation.LEFT),
            destination=ConnectorEndpoint(item=boxes[3], orientation=ConnectorOrientation.RIGHT),
            maxWidth=TEST_MAX_WIDTH,
            maxHeight=TEST_MAX_HEIGHT,
            margin=DEFAULT_MARGIN,
            searchAlgorithm=SearchAlgorithm.Dijkstra,
            simplify=True,
        )
        rawRequest: RoutingRequest = RoutingRequest(
            items=boxes,
            source=ConnectorEndpoint(item=boxes[0], orientation=ConnectorOrientation.LEFT),
            destination=ConnectorEndpoint(item=boxes[3], orientation=ConnectorOrientation.RIGHT),
            maxWidth=TEST_MAX_WIDTH,
            maxHeight=TEST_MAX_HEIGHT,
            margin=DEFAULT_MARGIN,
            searchAlgorithm=SearchAlgorithm.Dijkstra,
            simplify=False,
        )

        simplifiedResult: RoutingResult = self._router.route(request=simplifiedRequest)
        rawResult: RoutingResult = self._router.route(request=rawRequest)

        self._assertValidOrthogonalPath(
            result=simplifiedResult,
            expectedStart=Point(x=50, y=175),
            expectedEnd=Point(x=550, y=295),
        )
        self._assertValidOrthogonalPath(
            result=rawResult,
            expectedStart=Point(x=50, y=175),
            expectedEnd=Point(x=550, y=295),
        )
        self._assertNoCollinearWaypoints(waypoints=simplifiedResult.waypoints)
        self.assertLess(
            len(simplifiedResult.waypoints),
            len(rawResult.waypoints),
            'Simplified path should have fewer waypoints than raw grid path',
        )

    def testRouteZeroMargin(self):
        boxes: RoutingBoxes = self._makeDefaultBoxes()
        request: RoutingRequest = RoutingRequest(
            items=boxes,
            source=ConnectorEndpoint(item=boxes[0], orientation=ConnectorOrientation.LEFT),
            destination=ConnectorEndpoint(item=boxes[3], orientation=ConnectorOrientation.RIGHT),
            maxWidth=TEST_MAX_WIDTH,
            maxHeight=TEST_MAX_HEIGHT,
            margin=0,
            searchAlgorithm=SearchAlgorithm.Dijkstra,
            simplify=True,
        )

        result: RoutingResult = self._router.route(request=request)

        self._assertValidOrthogonalPath(
            result=result,
            expectedStart=Point(x=50, y=175),
            expectedEnd=Point(x=550, y=295),
        )

    def testBatchPrepareAndRouteMultipleConnectors(self):
        boxes: RoutingBoxes = self._makeDefaultBoxes()
        self._router.prepare(
            items=boxes,
            maxWidth=TEST_MAX_WIDTH,
            maxHeight=TEST_MAX_HEIGHT,
            margin=DEFAULT_MARGIN,
        )

        self.assertTrue(self._router.isPrepared, 'Router should report prepared after prepare()')

        firstResult: RoutingResult = self._router.routeConnector(
            source=ConnectorEndpoint(item=boxes[0], orientation=ConnectorOrientation.LEFT),
            destination=ConnectorEndpoint(item=boxes[3], orientation=ConnectorOrientation.RIGHT),
            simplify=True,
        )
        secondResult: RoutingResult = self._router.routeConnector(
            source=ConnectorEndpoint(item=boxes[0], orientation=ConnectorOrientation.TOP),
            destination=ConnectorEndpoint(item=boxes[2], orientation=ConnectorOrientation.LEFT),
            simplify=True,
        )

        self._assertValidOrthogonalPath(
            result=firstResult,
            expectedStart=Point(x=50, y=175),
            expectedEnd=Point(x=550, y=295),
        )
        self._assertValidOrthogonalPath(
            result=secondResult,
            expectedStart=Point(x=115, y=150),
            expectedEnd=Point(x=440, y=75),
        )

    def testRouteConnectorBeforePrepareRaises(self):
        boxes: RoutingBoxes = self._makeDefaultBoxes()
        with self.assertRaises(RuntimeError):
            self._router.routeConnector(
                source=ConnectorEndpoint(item=boxes[0], orientation=ConnectorOrientation.LEFT),
                destination=ConnectorEndpoint(item=boxes[3], orientation=ConnectorOrientation.RIGHT),
            )

    def testEmptyItemsReturnsNotFound(self):
        boxA: RoutingBox = RoutingBox(x=10, y=10, width=50, height=50, label='A')
        boxB: RoutingBox = RoutingBox(x=100, y=100, width=50, height=50, label='B')
        request: RoutingRequest = RoutingRequest(
            items=[],
            source=ConnectorEndpoint(item=boxA, orientation=ConnectorOrientation.RIGHT),
            destination=ConnectorEndpoint(item=boxB, orientation=ConnectorOrientation.LEFT),
            maxWidth=TEST_MAX_WIDTH,
            maxHeight=TEST_MAX_HEIGHT,
        )

        result: RoutingResult = self._router.route(request=request)

        self.assertFalse(result.found, 'Expected found=False when no items are provided')
        self.assertEqual(0, len(result.waypoints), 'Expected no waypoints')
        self.assertEqual(0, len(result.segments), 'Expected no segments')

    def testNotSetOrientationReturnsNotFound(self):
        boxes: RoutingBoxes = self._makeDefaultBoxes()
        request: RoutingRequest = RoutingRequest(
            items=boxes,
            source=ConnectorEndpoint(item=boxes[0], orientation=ConnectorOrientation.NOT_SET),
            destination=ConnectorEndpoint(item=boxes[3], orientation=ConnectorOrientation.RIGHT),
            maxWidth=TEST_MAX_WIDTH,
            maxHeight=TEST_MAX_HEIGHT,
        )

        result: RoutingResult = self._router.route(request=request)

        self.assertFalse(result.found, 'Expected found=False when orientation is NOT_SET')
        self.assertEqual(0, len(result.waypoints), 'Expected no waypoints')
        self.assertEqual(0, len(result.segments), 'Expected no segments')

    def testRoutingBoxGenericTagAndLabel(self):
        idBox: RoutingBox[int] = RoutingBox(x=50, y=150, width=130, height=50, label='Account', tag=42)
        typeBox: RoutingBox[str] = RoutingBox(x=400, y=130, width=130, height=50, label='Note', tag='UmlNote')

        self.assertEqual('Account', idBox.label)
        self.assertEqual(42, idBox.tag)
        self.assertEqual(180, idBox.right)
        self.assertEqual(200, idBox.bottom)
        self.assertEqual('Note', typeBox.label)
        self.assertEqual('UmlNote', typeBox.tag)

    def testCalculateOrientation(self):
        box: RoutingBox = RoutingBox(x=100, y=100, width=120, height=60, label='Target')

        leftSide: ConnectorOrientation = self._router.calculateOrientation(
            item=box,
            relativePoint=Point(x=2, y=30),
        )
        rightSide: ConnectorOrientation = self._router.calculateOrientation(
            item=box,
            relativePoint=Point(x=118, y=30),
        )

        self.assertEqual(ConnectorOrientation.LEFT, leftSide)
        self.assertEqual(ConnectorOrientation.RIGHT, rightSide)

    def _makeDefaultBoxes(self) -> RoutingBoxes:
        return [
            RoutingBox(x=50,  y=150, height=50,  width=130, label='Item 0'),
            RoutingBox(x=400, y=130, height=50,  width=130, label='Item 1'),
            RoutingBox(x=440, y=50,  height=50,  width=150, label='Item 2'),
            RoutingBox(x=420, y=270, height=50,  width=130, label='Item 3'),
            RoutingBox(x=270, y=110, height=150, width=50,  label='Item 4'),
        ]

    def _assertValidOrthogonalPath(self, result: RoutingResult, expectedStart: Point, expectedEnd: Point):
        self.assertTrue(result.found, 'Expected a routed path to be found')
        self.assertEqual(expectedStart, result.waypoints[0], 'Incorrect start waypoint')
        self.assertEqual(expectedEnd, result.waypoints[-1], 'Incorrect end waypoint')
        self.assertEqual(len(result.waypoints) - 1, len(result.segments), 'Segment count mismatch')

        for idx, segment in enumerate(result.segments):
            self.assertEqual(result.waypoints[idx], segment.start, 'Segment start does not match waypoint')
            self.assertEqual(result.waypoints[idx + 1], segment.end, 'Segment end does not match waypoint')
            isHorizontal: bool = segment.start.y == segment.end.y
            isVertical: bool = segment.start.x == segment.end.x
            self.assertTrue(
                isHorizontal or isVertical,
                f'Segment {segment.start} -> {segment.end} is not orthogonal',
            )

    def _assertNoCollinearWaypoints(self, waypoints: Points):
        """
        Assert that no three consecutive waypoints lie on the same straight
        line (same x or same y), verifying that simplify=True keeps only
        genuine 90-degree corners regardless of equal-cost tie-breaking.

            Collinear (fails - middle point is redundant):
                (35, 285) ----- (115, 285) ----- (565, 285)

            Non-collinear (passes - genuine 90-degree corner):
                (35, 175)
                   |
                (35, 285) ----- (565, 285)
        """
        for idx in range(1, len(waypoints) - 1):
            previous: Point = waypoints[idx - 1]
            current: Point = waypoints[idx]
            nextPoint: Point = waypoints[idx + 1]
            sameX: bool = previous.x == current.x and current.x == nextPoint.x
            sameY: bool = previous.y == current.y and current.y == nextPoint.y
            self.assertFalse(
                sameX or sameY,
                f'Waypoints {previous}, {current}, {nextPoint} are collinear',
            )


def suite() -> TestSuite:
    testSuite: TestSuite = TestSuite()
    testSuite.addTest(defaultTestLoader.loadTestsFromTestCase(testCaseClass=TestOrthogonalRouter))
    return testSuite


if __name__ == '__main__':
    unitTestMain()
