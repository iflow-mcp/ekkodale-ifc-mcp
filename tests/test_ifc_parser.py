import ifcopenshell
import pytest
from utils.ifc_parser import IfcParser
from utils.exceptions import IfcParserEntityInfoError, IfcParserEntityNotFoundError, IfcParserPropertyNotFoundError

@pytest.fixture(scope="module")
def parser():
    return IfcParser("tests/data/ifcs/Building-Architecture.ifc")

# --- Tests for load_file ---
def test_load_file(parser):
    assert parser.ifc_file is not None

# --- Tests for get_entity_types ---
def test_get_entity_types(parser):
    types = parser.get_entity_types()
    assert isinstance(types, list)
    assert len(types) > 0
    assert "IfcWall" in types
    assert "IfcSlab" in types
    assert "IfcWindow" not in types

# --- Tests for get_entity ---
def test_get_entity_is_none(parser):
    with pytest.raises(IfcParserEntityNotFoundError):
        parser.get_entity(1000)
    
def test_get_entity(parser):
    entity = parser.get_entity(262)
    assert entity is not None

# --- Tests for get_entities ---
def test_get_entities(parser):
    entities = parser.get_entities("IfcWall")
    assert isinstance(entities, list)
    assert len(entities) == 4
    
def test_get_entities_filtered(parser):
    entities = parser.get_entities("IfcSlab", [{"property_name": "PredefinedType", "valid_values": ["Floor"]}, {"property_name": "NetArea", "min": 10}])
    assert isinstance(entities, list)
    assert len(entities) == 0

# --- Tests for get_property_names ---
def test_get_property_names(parser):
    names = parser.get_property_names("IfcWall")
    assert isinstance(names, list)
    assert len(names) == 9
    assert "Qto_WallBaseQuantities.Width" in names
    assert "Qto_WallBaseQuantities.Length" in names
    assert "Qto_WallBaseQuantities.NetSideArea" in names

def test_get_property_names_empty(parser):
    names = parser.get_property_names("IfcWindow")
    assert isinstance(names, list)
    assert len(names) == 0

# --- Tests for get_info ---
def test_get_info(parser):
    entity = parser.get_entity(262)
    if entity:
        info = parser.get_info(entity)
        assert isinstance(info, dict)
        assert "id" in info
        assert "type" in info
        assert "Name" in info
        assert info["id"] == 262
        assert info["type"] == "IfcWall"
        assert info["Name"] == "house - outer wall - house right front"

def test_get_info_recursive(parser):
    entity = parser.get_entity(262)
    if entity:
        info = parser.get_info(entity, recursive=True)
        assert isinstance(info, dict)
        assert "id" in info
        assert "OwnerHistory" in info
        assert "OwningUser" in info["OwnerHistory"]

def test_get_info_invalid_entity(parser):
    invalid_wall = object()
    with pytest.raises(IfcParserEntityInfoError):
        parser.get_info(entity=invalid_wall)

# --- Tests for get_property_sets ---
def test_get_property_sets(parser):
    entity = parser.get_entity(262)
    if entity:
        psets = parser.get_property_sets(entity)
        assert isinstance(psets, dict)
        assert "Pset_WallCommon" in psets
        assert "Qto_WallBaseQuantities" in psets
        assert abs(psets["Qto_WallBaseQuantities"]["Length"] - 1800.00) < 1e-2
        assert abs(psets["Qto_WallBaseQuantities"]["Width"] - 200.00) < 1e-2
        assert abs(psets["Qto_WallBaseQuantities"]["NetSideArea"] - 6.35) < 1e-2

# --- Tests for filter_by_property ---
def test_filter_by_property(parser):
    # Prepare mock result_entities for filtering
    result_entities = [
        {"id": 1, "properties": {"length": 10}},
        {"id": 2, "properties": {"length": 20}},
        {"id": 3, "properties": {"length": 30}},
    ]
    filter_dict_entry = {"property_name": "length", "min": 15, "max": 25}
    filtered = parser.filter_by_property(result_entities, filter_dict_entry)
    assert isinstance(filtered, list)
    assert all(15 <= e["properties"]["length"] <= 25 for e in filtered)

def test_filter_by_property_invalid_property(parser):
    # Prepare mock result_entities for filtering
    result_entities = [
        {"id": 1, "properties": {"length": 10}},
        {"id": 2, "properties": {"length": 20}},
        {"id": 3, "properties": {"length": 30}},
    ]
    filter_dict_entry = {"property_name": "width", "min": 15, "max": 25}
    with pytest.raises(IfcParserPropertyNotFoundError):
        parser.filter_by_property(result_entities, filter_dict_entry)

def test_filter_by_property_invalid_range(parser):
    # Prepare mock result_entities for filtering
    result_entities = [
        {"id": 1, "properties": {"length": 10}},
        {"id": 2, "properties": {"length": 20}},
        {"id": 3, "properties": {"length": 30}},
    ]
    filter_dict_entry = {"property_name": "length", "min": 25, "max": 15}
    with pytest.raises(ValueError, match="min_value must be less than or equal to max_value"):
        parser.filter_by_property(result_entities, filter_dict_entry)