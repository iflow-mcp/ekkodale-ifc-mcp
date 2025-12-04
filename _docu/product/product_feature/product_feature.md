# Product Features

## General understanding of the given IFC file

Users can explore the IFC file to obtain a complete inventory of all element types present, retrieve which types are relevant for the building, view all available properties for each type, and access detailed information about individual elements. This enables efficient navigation and understanding of the building model, allowing users to answer questions such as "What element types exist in this file?", "What properties are available for walls?", or "Show details for a particular door." These capabilities support informed decision-making and streamlined model analysis.

**MCP tool calls used:**  
- `analyze_building_inventory` 
- `get_entity_types`  for all relevant types
- `get_property_names` for all available properties for each type
- `get_entity_info` & `get_property_sets` for a specific element

## Overall building inventory

This feature provides a comprehensive overview of all building elements and their quantities present in an IFC file, such as walls, windows, doors, slabs, and more. Users can ask questions like "What types of elements are in the building?" or "How many walls and doors does the building have?" This helps architects, planners, and facility managers quickly understand the composition of a building without manually inspecting the model.

**MCP tool calls used:**  
- `analyze_building_inventory`  
- `get_entity_types`

---

## Quantities
The quantities feature allows users to retrieve counts of specific entity types, such as the number of windows, doors, ramps, or any other building element. Typical questions include "How many windows are in the building?" or "How many ramps are there on each floor?" This is useful for estimating materials, planning logistics, or preparing for installation and maintenance tasks.

**MCP tool calls used:**  
- `analyze_building_inventory`
- `get_entities`  

---

## Filtering

Filtering enables users to narrow down building elements based on specific attributes or properties. For example, users can ask "Show me all doors with a fire rating above 30 minutes," or "List all walls higher than 3 meters." This feature supports targeted queries for compliance checks, specialized planning, or identifying elements that meet certain criteria.

**MCP tool calls used:**  
- `get_entities` 
- `get_entities_with_properties`

---

## Aggregations

The aggregations feature allows users to perform calculations on building element properties, such as finding the total area of all walls, the largest window, or the minimum and maximum values of a property across entities. It filters and provides the aggregation as statistics for specified properties. Example questions include "What is the total area of all walls?" or "Which window is the largest?" This supports cost estimation, resource planning, and optimization tasks.

**MCP tool calls used:**  
- `get_entities_with_properties`