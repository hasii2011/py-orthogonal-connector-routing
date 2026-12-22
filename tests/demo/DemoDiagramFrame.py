
from typing import cast
from typing import Optional

from logging import Logger
from logging import getLogger

from wx import BLACK
from wx import BLACK_PEN
from wx import Bitmap
from wx import Brush
from wx import Colour
from wx import DC
from wx import EVT_PAINT
from wx import FONTFAMILY_SWISS
from wx import FONTSTYLE_NORMAL
from wx import FONTWEIGHT_BOLD
from wx import FONTWEIGHT_NORMAL
from wx import Font
from wx import LIGHT_GREY
from wx import MemoryDC
from wx import PENSTYLE_DOT
from wx import PaintDC
from wx import PaintEvent
from wx import Pen
from wx import PenInfo
from wx import ScrolledWindow
from wx import Size
from wx import WHITE
from wx import WHITE_BRUSH
from wx import Window
from wx import PenStyle

from orthogonalrouting.models.AlgorithmResults import AlgorithmResults
from orthogonalrouting.models.Connection import Connections
from orthogonalrouting.models.IInput import IInput
from orthogonalrouting.models.logicModels.Connector import Connector
from orthogonalrouting.models.Point import Points
from tests.demo.DemoItem import DemoItems
from tests.demo.DiagramGenerator import DiagramGenerator

DEFAULT_WIDTH = 6000
A4_FACTOR:    float = 1.41

PIXELS_PER_UNIT_X: int = 20
PIXELS_PER_UNIT_Y: int = 20


DEFAULT_PEN:       Pen    = BLACK_PEN
DEFAULT_BRUSH:     Brush  = WHITE_BRUSH
DEFAULT_FONT_SIZE: int    = 10
LEAD_LINE_COLOR:     Colour = Colour(100, 149, 237)
INTERSECTION_COLOR:  Colour = Colour(220, 60, 60)
INTERSECTION_RADIUS: int    = 3
PATH_COLOR:          Colour = Colour(0, 150, 0)
PATH_WIDTH:          int    = 3


class DemoDiagramFrame(ScrolledWindow):

    def __init__(self, parent: Window):

        super().__init__(parent)

        self.logger: Logger = getLogger(__name__)

        self.maxWidth:  int  = DEFAULT_WIDTH
        self.maxHeight: int = int(self.maxWidth / A4_FACTOR)  # 1.41 is for A4 support

        nbrUnitsX: int = int(self.maxWidth / PIXELS_PER_UNIT_X)
        nbrUnitsY: int = int(self.maxHeight / PIXELS_PER_UNIT_Y)
        initPosX:  int = 0
        initPosY:  int = 0
        self.SetScrollbars(PIXELS_PER_UNIT_X, PIXELS_PER_UNIT_Y, nbrUnitsX, nbrUnitsY, initPosX, initPosY, False)

        # paint related
        size: Size = self.GetSize()
        w: int = size.GetWidth()
        h: int = size.GetHeight()
        self._workingBitmap    = Bitmap(w, h)   # double buffering
        self._backgroundBitmap = Bitmap(w, h)

        self.SetBackgroundColour(WHITE)

        self._stroke: Pen   = DEFAULT_PEN
        self._fill:   Brush = DEFAULT_BRUSH

        self._textColor:   Colour = BLACK
        self._defaultFont: Font   = Font(DEFAULT_FONT_SIZE, FONTFAMILY_SWISS, FONTSTYLE_NORMAL, FONTWEIGHT_NORMAL)
        self._nameFont:    Font   = Font(DEFAULT_FONT_SIZE, FONTFAMILY_SWISS, FONTSTYLE_NORMAL, FONTWEIGHT_BOLD)

        self._diagramGenerator:  DiagramGenerator = cast(DiagramGenerator, None)
        self._showLeadLines:     bool             = True
        self._showIntersections: bool             = True
        self._showConnectorPath: bool             = True

        self.Bind(EVT_PAINT, self.onPaint)

    @property
    def diagramGenerator(self):
        return self._diagramGenerator

    @diagramGenerator.setter
    def diagramGenerator(self, value):
        self._diagramGenerator = value

    @property
    def showLeadLines(self) -> bool:
        return self._showLeadLines

    @showLeadLines.setter
    def showLeadLines(self, value: bool):
        self._showLeadLines = value

    @property
    def showIntersections(self) -> bool:
        return self._showIntersections

    @showIntersections.setter
    def showIntersections(self, value: bool):
        self._showIntersections = value

    @property
    def showConnectorPath(self) -> bool:
        return self._showConnectorPath

    @showConnectorPath.setter
    def showConnectorPath(self, value: bool):
        self._showConnectorPath = value

    def onPaint(self, _event: PaintEvent):

        dc: PaintDC = PaintDC(self)

        size: Size = self.GetSize()
        w: int = size.GetWidth()
        h: int = size.GetHeight()

        mem: MemoryDC = self.createDC(w, h)
        mem.SetBackground(Brush(self.GetBackgroundColour()))
        mem.Clear()

        x, y = self.CalcUnscrolledPosition(0, 0)

        self._drawGrid(memDC=mem, width=w, height=h, startX=x, startY=y)

        algorithmResults: Optional[AlgorithmResults] = self._diagramGenerator.algorithmResults
        if algorithmResults is not None:
            if self._showLeadLines is True:
                self.drawConnections(dc=mem, connections=algorithmResults.connections)
            if self._showIntersections is True:
                self.drawIntersections(dc=mem, intersections=algorithmResults.intersections)

        demoItems: DemoItems = self._diagramGenerator.demoItems
        for idx, item in enumerate(demoItems):
            self.drawNode(dc=mem, item=item, name=f'Item {idx}')

        connector: Optional[Connector] = self._diagramGenerator.connector
        if connector is not None and self._showConnectorPath is True:
            self.drawConnectorPath(dc=mem, connector=connector)

        dc.Blit(0, 0, w, h, mem, x, y)

    def createDC(self, w: int, h: int) -> MemoryDC:
        """
        Create a DC,
        Args:
            w:  frame width
            h:  frame height

        Returns: A device context
        """
        dc: MemoryDC = MemoryDC()

        bm = self._workingBitmap
        # cache the bitmap, to avoid creating a new one at each refresh.
        # only recreate it if the size of the window has changed
        if (bm.GetWidth(), bm.GetHeight()) != (w, h):
            bm = self._workingBitmap = Bitmap(w, h)
        dc.SelectObject(bm)

        dc.SetBackground(Brush(self.GetBackgroundColour()))
        dc.Clear()
        self.PrepareDC(dc)

        return dc

    def drawConnections(self, dc: DC, connections: Connections):
        """
        Draw the orthogonal lead lines produced by the path finder.

        Args:
            dc:          Device context to draw onto.
            connections: Lead line segments to render.
        """
        savePen: Pen = dc.GetPen()
        leadPen: Pen = Pen(LEAD_LINE_COLOR, 1)
        dc.SetPen(leadPen)

        for connection in connections:
            dc.DrawLine(connection.start.x, connection.start.y, connection.end.x, connection.end.y)

        dc.SetPen(savePen)

    def drawIntersections(self, dc: DC, intersections: Points):
        """
        Draw small filled markers at each lead-line intersection point.

        Args:
            dc:            Device context to draw onto.
            intersections: Computed intersection vertices to render.
        """
        savePen:          Pen   = dc.GetPen()
        saveBrush:        Brush = dc.GetBrush()
        intersectionPen:  Pen   = Pen(INTERSECTION_COLOR, 1)
        intersectionBrush: Brush = Brush(INTERSECTION_COLOR)
        dc.SetPen(intersectionPen)
        dc.SetBrush(intersectionBrush)

        for point in intersections:
            dc.DrawCircle(point.x, point.y, INTERSECTION_RADIUS)

        dc.SetPen(savePen)
        dc.SetBrush(saveBrush)

    def drawConnectorPath(self, dc: DC, connector: Connector):
        """
        Draw the routed orthogonal shortest path for connector on top of
        the diagram items.

        Args:
            dc:        Device context to draw onto.
            connector: Connector whose connectorPath segments are rendered.
        """
        savePen: Pen = dc.GetPen()
        pathPen: Pen = Pen(PATH_COLOR, PATH_WIDTH)
        dc.SetPen(pathPen)

        for segment in connector.connectorPath:
            dc.DrawLine(segment.start.x, segment.start.y, segment.end.x, segment.end.y)

        dc.SetPen(savePen)

    def drawNode(self, dc: DC, item: IInput, name: str = 'TBD'):

        savePen:   Pen   = dc.GetPen()
        saveBrush: Brush = dc.GetBrush()

        dc.SetPen(self._stroke)
        dc.SetBrush(self._fill)

        x:      int = item.x
        y:      int = item.y
        width:  int = item.width
        height: int = item.height

        dc.DrawRectangle(x=x, y=y, width=width, height=height)
        (headerX, headerY, headerW, headerH) = self._drawHeader(dc=dc, item=item, name=name)
        y = headerY + headerH

        dc.DrawLine(x, y + 10, x + width, y + 10)

        dc.SetPen(savePen)
        dc.SetBrush(saveBrush)

    def _drawGrid(self, memDC: DC, width: int, height: int, startX: int, startY: int):

        # self.clsLogger.info(f'{width=} {height=} {startX=} {startY=}')
        savePen = memDC.GetPen()

        newPen: Pen = self._getGridPen()
        memDC.SetPen(newPen)

        self._drawHorizontalLines(memDC=memDC, width=width, height=height, startX=startX, startY=startY)
        self._drawVerticalLines(memDC=memDC,   width=width, height=height, startX=startX, startY=startY)
        memDC.SetPen(savePen)

    def _drawHorizontalLines(self, memDC: DC, width: int, height: int, startX: int, startY: int):

        x1:   int = 0
        x2:   int = startX + width
        stop: int = height + startY
        step: int = 25
        for movingY in range(startY, stop, step):
            memDC.DrawLine(x1, movingY, x2, movingY)

    def _drawVerticalLines(self, memDC: DC, width: int, height: int, startX: int, startY: int):

        y1:   int = 0
        y2:   int = startY + height
        stop: int = width + startX
        step: int = 25

        for movingX in range(startX, stop, step):
            memDC.DrawLine(movingX, y1, movingX, y2)

    def _getGridPen(self) -> Pen:

        gridLineColor: Colour   = LIGHT_GREY
        gridLineStyle: PenStyle = PENSTYLE_DOT

        pen:           Pen    = Pen(PenInfo(gridLineColor).Style(gridLineStyle).Width(1))

        return pen

    def _drawHeader(self, dc: DC, item: IInput, name: str):
        """
        Calculate the class header position and size and display it if
        a draw is True

        Args:
            dc:

        Returns: tuple (x, y, w, h) = position and size of the header
        """
        dc.SetFont(self._defaultFont)
        dc.SetTextForeground(self._textColor)

        x: int = item.x
        y: int = item.y

        w = item.width
        h = 0

        # define space between the text and line
        lth = dc.GetTextExtent("*")[1] // 2

        # from where begin the text
        h += lth

        # draw a pyutClass name
        # name: str = self._name
        dc.SetFont(self._nameFont)
        nameWidth: int = self._textWidth(dc, name)

        dc.DrawText(name, x + (w - nameWidth) // 2, y + h)

        dc.SetFont(self._defaultFont)
        h += self._textHeight(dc, str(name)) // 2
        return x, y, w, h

    def _textWidth(self, dc: DC, text: str):
        width = dc.GetTextExtent(text)[0]
        return width

    def _textHeight(self, dc: DC, text: str):
        height = dc.GetTextExtent(text)[1]
        return height

    # def _computeShapeCenter(self, node: Node) -> Point:
    #
    #     centeredPoint: Point = Point(x=node.location.x + (node.size.width // 2), y=node.location.y + (node.size.height // 2))
    #
    #     return centeredPoint
