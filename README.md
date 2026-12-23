[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-green.svg)](https://github.com/hasii2011/py-orthogonal-connector-routing/graphs/commit-activity)
[![CI](https://github.com/hasii2011/py-orthogonal-connector-routing/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/hasii2011/py-orthogonal-connector-routing/actions/workflows/ci.yml)
[![PyPI version](https://badge.fury.io/py/orthogonalrouting.svg)](https://badge.fury.io/py/orthogonalrouting)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](LICENSE)
[![Made with Python](https://img.shields.io/badge/Made%20with-Python-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![GitHub Copilot: No](https://img.shields.io/badge/GitHub_Copilot-No-red?logo=github&style=flat-square)](https://github.com/hasii2011/code-ally-basic/wiki/GitHub-Copilot)

Based on [OrthogonalConnectorRouting](https://github.com/Bukk94/OrthogonalConnectorRouting).

## Installation

```bash
pip install orthogonalrouting
```

For development (tests and type checking) or the wxPython demo:

```bash
pip install -e '.[test,deploy]'   # development & tests
pip install -e '.[demo]'          # optional wxPython demo
```

## Usage

### Single Connector

```python
from orthogonalrouting import ConnectorEndpoint
from orthogonalrouting import ConnectorOrientation
from orthogonalrouting import DEFAULT_MARGIN
from orthogonalrouting import OrthogonalRouter
from orthogonalrouting import RoutingBox
from orthogonalrouting import RoutingRequest

boxes = [
    RoutingBox(x=50,  y=150, width=130, height=50,  label='Item 0'),
    RoutingBox(x=400, y=130, width=130, height=50,  label='Item 1'),
    RoutingBox(x=440, y=50,  width=150, height=50,  label='Item 2'),
    RoutingBox(x=420, y=270, width=130, height=50,  label='Item 3'),
    RoutingBox(x=270, y=110, width=50,  height=150, label='Item 4'),
]

request = RoutingRequest(
    items=boxes,
    source=ConnectorEndpoint(item=boxes[0], orientation=ConnectorOrientation.LEFT),
    destination=ConnectorEndpoint(item=boxes[3], orientation=ConnectorOrientation.RIGHT),
    maxWidth=800,
    maxHeight=450,
    margin=DEFAULT_MARGIN,
    simplify=True,  # collapse collinear grid points to 90-degree corners
)

router = OrthogonalRouter()
result = router.route(request)

if result.found:
    print(result.waypoints)  # ordered source -> destination Points
    print(result.segments)   # ordered Connection segments
```

### Multiple Connectors (Reuse the Routing Graph)

When routing multiple connectors against the same set of boxes, call `prepare()` once and reuse the graph with `routeConnector()`:

```python
router = OrthogonalRouter()
router.prepare(items=boxes, maxWidth=800, maxHeight=450, margin=DEFAULT_MARGIN)

first = router.routeConnector(
    source=ConnectorEndpoint(item=boxes[0], orientation=ConnectorOrientation.LEFT),
    destination=ConnectorEndpoint(item=boxes[3], orientation=ConnectorOrientation.RIGHT),
)
second = router.routeConnector(
    source=ConnectorEndpoint(item=boxes[0], orientation=ConnectorOrientation.TOP),
    destination=ConnectorEndpoint(item=boxes[2], orientation=ConnectorOrientation.LEFT),
)
```

> `RoutingBox` is generic (`RoutingBox[T]`), so you can attach a typed `tag` (e.g., an ID or domain object reference) without coupling this package to your UI or model classes. You can also pass any custom subclass of `IInput`.

### Running the Demo

With the optional `demo` extra installed:

```bash
python -m tests.demo.DemoOrthogonalRouting
```

Press **File → Default Demo (`Ctrl-D`)** to compute and draw the route. Use the **View** menu to toggle lead lines, intersection markers, and the routed path.

## Developer Notes
This project uses [buildlackey](https://github.com/hasii2011/buildlackey) for day-to-day development builds

___

## Note
For all kinds of problems, requests, enhancements, bug reports, etc.,
drop me an e-mail.
Written by <a href="mailto:humberto.a.sanchez.ii@gmail.com?subject=Hello Humberto">Humberto A. Sanchez II</a>  (C) 2026

---
> [!NOTE]
> **I do not consent to GitHub's use of this project's code in Copilot.** See our [GitHub Copilot Statement](https://github.com/hasii2011/code-ally-basic/wiki/GitHub-Copilot) for details.
