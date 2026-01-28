from fastmcp import FastMCP
from utils.exceptions import IfcParserPropertyNotFoundError
from middleware.mcp_error_handling import IfcMcpErrorHandlingMiddleware
from utils.data_processing import compute_aggregated_results, sanitize_info
from utils.ifc_parser import IfcParser
from typing import Any, Dict, List, Optional
from schemas.io_schemas import GetEntitiesResponse, GetPropertyNamesResponse, FilterDict

mcp = FastMCP(name="IFC MCP Server", instructions="This is an MCP server for processing IFC4 files using FastMCP.")
mcp.add_middleware(IfcMcpErrorHandlingMiddleware())

# --------- MCP Prompts ---------

# --------- MCP Tools ---------
@mcp.tool(
    name="get_entity_types",
    description="Retrieve all entity types from an IFC file.",
    tags=["IFC", "Entity Types"]
)
def get_entity_types(file_path: str) -> List[str]:
    """
    Get all entity types from an IFC file.
    
    Example queries this tool can answer:
    - "What entity types are present in the IFC file?"
  
    :param file_path: Path to the IFC file.
    :return: List of entity types in the IFC file.
    """ 
    parser = IfcParser(file_path=file_path)
    return parser.get_entity_types()

@mcp.tool(
    name="get_entities",
    description="Retrieve entities of a specific type from an IFC file, optionally filtered by attributes.",
    tags=["IFC", "Entities", "Filter for Attributes"]
)
def get_entities(file_path: str, entity_type: str, filter_dict: Optional[List[FilterDict]] = None) -> GetEntitiesResponse:
    """
    Retrieve entities of a specific type from an IFC file, optionally filtered by attributes. Attributes can be filtered by a numerical range (min/max value), valid values (str/int), or a search string (substring).
    
    Example queries this tool can answer:
    - "List all {entitiy_type} entities in the IFC file at {file_path}."
    - "What are the floors in the IFC file at {file_path}?" -> {entity_type} = "IfcSlab", filter_dict = [{"property_name": "PredefinedType", "valid_values": ["Floor"]}]
    - "What are the tables in the IFC file at {file_path}?" -> {entity_type} = "IfcFurniture", filter_dict = [{"property_name": "PredefinedType", "valid_values": ["TABLE"]}]
    - "What are walls with a name containing 'Interior' in the IFC file at {file_path}?" -> {entity_type} = "IfcWall", filter_dict = [{"property_name": "Name", "valid_substring": "Interior"}]

    :param file_path: Path to the IFC file.
    :param entity_type: The type of entity to retrieve (e.g., 'IfcSpace').
    :param filter_dict: Optional dictionary to filter entities by attributes. It is a list of dictionaries, each containing a property name and optionally a min values, a max value or its valid values.
    :return: Dictionary containing the entity type, a list of entities matching the criteria, and the count of entities.
    """
    if filter_dict is None: filter_dict = []
    
    parser = IfcParser(file_path=file_path)

    entities =  parser.get_entities(entity_type, filter_dict)
    return {
        "entity_type": entity_type,
        "entities": [
            parser.get_info(entity, recursive=False) for entity in entities],
        "count": len(entities)
    }

@mcp.tool(
    name="get_entity_info",
    description="Get information about a specific entity in an IFC file.",
    tags=["IFC", "Entity Info"]
)
def get_entity_info(file_path: str, id: int, recursive: bool = False) -> Dict[str, Any]:
    """
    Get information about a specific entity in an IFC file.
    
    Example queries this tool can answer:
    - "Tell me more about the entity with ID {id} in the IFC file at {file_path}."
  
    :param file_path: Path to the IFC file.
    :param id: ID of the entity to retrieve information for.
    :param recursive: Whether to retrieve information recursively.
    :return: Information about the entity.
    """
    parser = IfcParser(file_path=file_path)
    entity = parser.get_entity(id)
    info = parser.get_info(entity, recursive=recursive)
    
    return sanitize_info(info)

@mcp.tool(
    name="get_property_sets",
    description="Get property sets or a subset of relevant properties for a specific entity in an IFC file.",
    tags=["IFC", "Property Sets", "Properties"]
)
def get_property_sets(file_path: str, id: int, relevant_properties: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Get property sets for a specific entity in an IFC file.
    
    Example queries this tool can answer:
    - "What are the properties for the entity with ID {id} in the IFC file at {file_path}?"
    - "What are the properties {relevant_properties} for the entity with ID {id} in the IFC file at {file_path}?"
  
    :param file_path: Path to the IFC file.
    :param id: ID of the entity to retrieve property sets for.
    :param relevant_properties: Optional list of property names to filter the results.
    :return: Dictionary of the id and the property sets of the entity.
    """
    if relevant_properties is None: relevant_properties = []
    
    parser = IfcParser(file_path=file_path)
    entity = parser.get_entity(id)
    if not entity:
        return {"error": "Entity not found"}
    
    properties = parser.get_property_sets(entity, relevant_properties=relevant_properties)
    return {
        "id": id,
        "properties": properties
    }

@mcp.tool(
    name="get_property_names",
    description="Get the property names for a specific entity type in an IFC file.",
    tags=["IFC", "Property Names"]
)
def get_property_names(file_path: str, entity_type: str) -> GetPropertyNamesResponse:
    """
    Get the property names for a specific entity type in an IFC file.
    
    Example queries this tool can answer:
    - "What are the possible properties for the entity type {entity_type} in the IFC file at {file_path}?"
  
    :param file_path: Path to the IFC file.
    :param entity_type: The type of entity to retrieve property names for (e.g., 'IfcSpace').
    :return: Dictionary of type and a list of property names for the specified entity type.
    """
    parser = IfcParser(file_path=file_path)
    properties = parser.get_property_names(entity_type)
    return {
        "type": entity_type,
        "property_names": properties
    }
    
    
@mcp.tool(
    name="get_entities_with_properties",
    description="Retrieve entities of a specific type from an IFC file, optionally filtered by attributes or properties, including their relevant properties.",
    tags=["IFC", "Entities", "Properties"]
)
def get_entities_with_properties(file_path: str, entity_type: str, filter_dict: Optional[List[FilterDict]] = None, relevant_properties: Optional[List[str]] = None) -> GetEntitiesResponse:
    """
    Retrieve entities of a specific type from an IFC file, including their (relevant) properties.
    It filters entities based on the provided filter_dict and retrieves relevant properties from relevant_properties. Properties can be filtered by a numerical range (min/max value), valid values (str/int), or a search string (substring).
    It also returns statistics for the relevant properties.
    
    Example queries this tool can answer:
    - "Tell me about the properties {relevant_properties} of all {entity_type} entities in the IFC file at {file_path}."
    - "Tell me about the properties {relevant_properties} of all floors > 25qm in the IFC file at {file_path}." -> {entity_type} = "IfcSlab", filter_dict = [{"property_name": "PredefinedType", "valid_values": ["Floor"]}, {"property_name": "NetArea", "min": 25}]
    - "Tell me about the properties {relevant_properties} of all walls with a name containing 'Interior' in the IFC file at {file_path}." -> {entity_type} = "IfcWall", filter_dict = [{"property_name": "Name", "valid_substring": "Interior"}]
    
    :param file_path: Path to the IFC file.
    :param entity_type: The type of entity to retrieve (e.g., 'IfcSlab').
    :param filter_dict: Optional list of dictionaries to filter entities by attributes and properties.  
    :param relevant_properties: Optional list of property names to filter the results.
    :return: Dictionary containing the entity type, a list of (filtered) entities matching the criteria with their (relevant) properties, the count of entities, and statistics for sums, means,.. for each relevant property.
    """
    if filter_dict is None: filter_dict = []
    if relevant_properties is None: relevant_properties = []
    
    parser = IfcParser(file_path=file_path)
    property_names = parser.get_property_names(entity_type)
    
    # validate relevant_properties against property_names
    if not all(item in property_names for item in relevant_properties): 
        raise IfcParserPropertyNotFoundError(
            f"Some of the relevant properties {relevant_properties} are not found in the entity type {entity_type}. Available properties: {property_names}"
        )
    
    entities =  parser.get_entities(entity_type, filter_dict)

    result_entities = [
            {
                "id": entity.id(),
                "properties": parser.get_property_sets(entity, relevant_properties=relevant_properties)
            }
            for entity in entities]
    
    # get filters for properties only 
    attribute_names_set = set()
    for entity in entities:
        attribute_names_set.update(entity.__dict__.keys())
    property_filter_dict = [x for x in filter_dict if x['property_name'] not in attribute_names_set]
    
    # validate property filters against property_names
    property_filter_names = [x['property_name'] for x in property_filter_dict]
    if not all(item in property_names for item in property_filter_names):
        raise IfcParserPropertyNotFoundError(
            f"Some of the property filters {property_filter_names} are not found in the entity type {entity_type}. Available properties: {property_names}"
        )
    
    for dict_entry in property_filter_dict:
        result_entities = parser.filter_by_property(result_entities, filter_dict_entry=dict_entry)

    stats = {}
    for property in relevant_properties:
        stats[property] = compute_aggregated_results(result_entities, IfcParser.PROPERTY_PREFIX + property)
    
    return {
        "entity_type": entity_type,
        "count": len(result_entities),
        "stats": stats,
        "entities": result_entities
    }

@mcp.tool(
    name="analyze_building_inventory",
    description="Get a comprehensive inventory of all building elements with counts and basic statistics.",
    tags=["IFC", "Workflow", "Building Analysis", "Inventory"]
)
def analyze_building_inventory(file_path: str) -> Dict[str, Any]:
    """
    Analyze the complete building inventory, providing counts and basic information for all element types.
    
    :param file_path: Path to the IFC file.
    :return: Comprehensive building inventory with counts.
    """
    parser = IfcParser(file_path=file_path)
    entity_types = parser.get_entity_types()
    
    inventory = {}
    total_elements = 0
    
    for entity_type in entity_types:
        entities = parser.get_entities(entity_type)
        count = len(entities)
        total_elements += count
        
        inventory_item = {
            "count": count,
            "percentage_of_total": 0.0 
        }
        
        inventory[entity_type] = inventory_item
    
    # Calculate percentages
    for entity_type in inventory:
        if total_elements > 0:
            inventory[entity_type]["percentage_of_total"] = round(
                (inventory[entity_type]["count"] / total_elements) * 100, 2
            )
    
    return {
        "total_elements": total_elements,
        "total_entity_types": len(entity_types),
        "inventory": inventory
    }



# --------- MAIN ---------
if __name__ == "__main__":
    import sys
    transport = sys.argv[1] if len(sys.argv) > 1 else "stdio"
    
    if transport == "http":
        mcp.run(
            transport="http",
            host="0.0.0.0",     
            port=8000,               
            log_level="DEBUG",       
        )
    else:
        # Default to stdio for MCP client compatibility
        mcp.run(transport="stdio")
    
app = mcp.app
