
"""
Public package surface for orthogonalrouting.

Re-exports the supported API at the top level to provide:
- Shallow, convenient imports for callers without referencing internal subpackages.
- An explicit public contract via __all__ separating API from internal modules.
- Freedom to reorganize internal subpackages without breaking downstream callers.
"""

from typing import List

from orthogonalrouting._version import __version__

from orthogonalrouting.api.RoutingBox import RoutingBox
from orthogonalrouting.api.RoutingBox import RoutingBoxes
from orthogonalrouting.api.RoutingTypes import DEFAULT_MARGIN
from orthogonalrouting.api.RoutingTypes import ConnectorEndpoint
from orthogonalrouting.api.RoutingTypes import RoutingRequest
from orthogonalrouting.api.RoutingTypes import RoutingResult
from orthogonalrouting.api.OrthogonalRouter import OrthogonalRouter

from orthogonalrouting.enumerations.SearchAlgorithm import SearchAlgorithm
from orthogonalrouting.enumerations.ConnectorOrientation import ConnectorOrientation

from orthogonalrouting.models.IInput import IInput
from orthogonalrouting.models.IInput import InputList
from orthogonalrouting.models.Point import Point
from orthogonalrouting.models.Point import Points
from orthogonalrouting.models.Connection import Connection
from orthogonalrouting.models.Connection import Connections
from orthogonalrouting.models.logicModels.Connector import ConnectorPath

__all__: List[str] = [
    '__version__',
    'DEFAULT_MARGIN',
    'RoutingBox',
    'RoutingBoxes',
    'ConnectorEndpoint',
    'RoutingRequest',
    'RoutingResult',
    'OrthogonalRouter',
    'ConnectorOrientation',
    'SearchAlgorithm',
    'Point',
    'Points',
    'Connection',
    'Connections',
    'ConnectorPath',
    'IInput',
    'InputList',
]
