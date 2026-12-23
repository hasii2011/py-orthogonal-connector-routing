
from typing import Sequence

from dataclasses import field
from dataclasses import dataclass

from orthogonalrouting.enumerations.SearchAlgorithm import SearchAlgorithm
from orthogonalrouting.enumerations.ConnectorOrientation import ConnectorOrientation

from orthogonalrouting.models.IInput import IInput
from orthogonalrouting.models.Point import Points
from orthogonalrouting.models.Point import pointsFactory
from orthogonalrouting.models.Connection import Connections
from orthogonalrouting.models.Connection import connectionsFactory
from orthogonalrouting.models.logicModels.Connector import ConnectorPath
from orthogonalrouting.models.logicModels.Connector import connectorPathFactory

DEFAULT_MARGIN: int = 15


@dataclass
class ConnectorEndpoint:
    """
    Identifies a box and the side where a connector attaches.
    """

    item:        IInput
    orientation: ConnectorOrientation


@dataclass
class RoutingRequest:
    """
    Parameters for routing a single orthogonal connector across a set of items.
    """

    items:       Sequence[IInput]
    source:      ConnectorEndpoint
    destination: ConnectorEndpoint
    maxWidth:    int
    maxHeight:   int
    margin:          int             = DEFAULT_MARGIN
    searchAlgorithm: SearchAlgorithm = SearchAlgorithm.Dijkstra
    simplify:        bool            = True


@dataclass
class RoutingResult:
    """
    Output of an orthogonal routing calculation.

    * waypoints holds the ordered source-to-destination polyline points (simplified to corners when simplify=True).
    * segments holds the matching ordered Connection objects derived from waypoints.
    * leadLines and intersections provide diagnostic overlays from the routing grid.
    """

    waypoints:    Points         = field(default_factory=pointsFactory)
    segments:      ConnectorPath = field(default_factory=connectorPathFactory)
    leadLines:     Connections   = field(default_factory=connectionsFactory)
    intersections: Points        = field(default_factory=pointsFactory)

    @property
    def found(self) -> bool:
        return len(self.waypoints) > 0
