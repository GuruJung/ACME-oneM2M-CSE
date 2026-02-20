"""Unit tests for acme.etc.GeoTools – geo-coordinates, geoJSON, shapely helpers."""

import json
import pytest

from acme.etc.GeoTools import (
    getGeoPoint,
    getGeoPolygon,
    isLocationInsidePolygon,
    geoWithin,
    geoContains,
    geoIntersects,
    getGeoShape,
)
from acme.etc.Types import GeometryType
from shapely import Point, Polygon, LineString


# ---------------------------------------------------------------------------
# getGeoPoint
# ---------------------------------------------------------------------------

class TestGetGeoPoint:

    def test_from_dict(self):
        jsn = {"type": "Point", "coordinates": [1.0, 2.0]}
        assert getGeoPoint(jsn) == (1.0, 2.0)

    def test_from_string(self):
        jsn = json.dumps({"type": "Point", "coordinates": [3.5, 4.5]})
        assert getGeoPoint(jsn) == (3.5, 4.5)

    def test_none(self):
        assert getGeoPoint(None) is None

    def test_wrong_type(self):
        jsn = {"type": "Polygon", "coordinates": [[[0, 0]]]}
        assert getGeoPoint(jsn) is None

    def test_invalid_json_string(self):
        assert getGeoPoint("not json") is None

    def test_no_coordinates(self):
        jsn = {"type": "Point"}
        assert getGeoPoint(jsn) is None


# ---------------------------------------------------------------------------
# getGeoPolygon
# ---------------------------------------------------------------------------

class TestGetGeoPolygon:

    def test_from_dict(self):
        coords = [[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]]
        jsn = {"type": "Polygon", "coordinates": coords}
        result = getGeoPolygon(jsn)
        assert result == coords[0]

    def test_from_string(self):
        coords = [[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]]
        jsn = json.dumps({"type": "Polygon", "coordinates": coords})
        result = getGeoPolygon(jsn)
        assert result == coords[0]

    def test_none(self):
        assert getGeoPolygon(None) is None

    def test_wrong_type(self):
        jsn = {"type": "Point", "coordinates": [1, 2]}
        assert getGeoPolygon(jsn) is None

    def test_invalid_json_string(self):
        assert getGeoPolygon("{bad") is None

    def test_no_coordinates(self):
        jsn = {"type": "Polygon"}
        assert getGeoPolygon(jsn) is None


# ---------------------------------------------------------------------------
# isLocationInsidePolygon
# ---------------------------------------------------------------------------

class TestIsLocationInsidePolygon:

    _square = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]

    def test_inside(self):
        assert isLocationInsidePolygon(self._square, (5, 5)) is True

    def test_outside(self):
        assert isLocationInsidePolygon(self._square, (15, 15)) is False

    def test_on_edge(self):
        # Shapely considers points on the boundary as NOT contained
        assert isLocationInsidePolygon(self._square, (0, 5)) is False


# ---------------------------------------------------------------------------
# geoWithin / geoContains / geoIntersects
# ---------------------------------------------------------------------------

class TestGeoSpatialOps:

    def test_point_within_polygon(self):
        point = (5, 5)
        polygon = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]
        assert geoWithin(GeometryType.Point, point, GeometryType.Polygon, polygon) is True

    def test_point_not_within_polygon(self):
        point = (15, 15)
        polygon = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]
        assert geoWithin(GeometryType.Point, point, GeometryType.Polygon, polygon) is False

    def test_polygon_contains_point(self):
        polygon = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]
        point = (5, 5)
        assert geoContains(GeometryType.Polygon, polygon, GeometryType.Point, point) is True

    def test_intersects_overlapping_lines(self):
        line_a = [(0, 0), (10, 10)]
        line_b = [(0, 10), (10, 0)]
        assert geoIntersects(GeometryType.LineString, line_a, GeometryType.LineString, line_b) is True

    def test_intersects_non_overlapping(self):
        line_a = [(0, 0), (1, 1)]
        line_b = [(10, 10), (20, 20)]
        assert geoIntersects(GeometryType.LineString, line_a, GeometryType.LineString, line_b) is False


# ---------------------------------------------------------------------------
# getGeoShape
# ---------------------------------------------------------------------------

class TestGetGeoShape:

    def test_point(self):
        shape = getGeoShape(GeometryType.Point, (1, 2))
        assert isinstance(shape, Point)

    def test_linestring(self):
        shape = getGeoShape(GeometryType.LineString, [(0, 0), (1, 1)])
        assert isinstance(shape, LineString)

    def test_polygon(self):
        shape = getGeoShape(GeometryType.Polygon, [(0, 0), (1, 0), (1, 1), (0, 0)])
        assert isinstance(shape, Polygon)

    def test_invalid_shape_raises(self):
        with pytest.raises(ValueError):
            getGeoShape(GeometryType.Point, "not-a-tuple")

    def test_multipolygon_invalid_raises(self):
        with pytest.raises(ValueError):
            getGeoShape(GeometryType.MultiPolygon, "bad")
