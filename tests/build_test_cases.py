import os
import json
from utils.ifc_parser import IfcParser
from utils.data_processing import compute_aggregated_results

# Paths
DATA_DIR = os.path.join('tests', 'data')
INSTRUCTIONS_PATH = os.path.join(DATA_DIR, 'instructions.json')
IFC_FILE_PATH = os.path.join(DATA_DIR, 'ifcs', '381_32_ARC_MOD_LEI_241025.ifc')
OUTPUT_PATH = os.path.join(DATA_DIR, 'test_cases.json')

# Load instructions
with open(INSTRUCTIONS_PATH, 'r', encoding='utf-8') as f:
    instructions_data = json.load(f)
instructions = instructions_data.get('instructions', [])

# Initialize parser and load IFC file
parser = IfcParser(IFC_FILE_PATH)
test_cases = []


for instr in instructions:
    question = instr.get('question')
    entity_type = instr.get('entity')
    attribute = instr.get('attribute')
    aggregation = instr.get('aggregation')
    filter_dict = instr.get('filter') or []

    # Filter by entity attribute (e.g., PredefinedType)
    entities = parser.get_entities(entity_type, filter_dict)

    # Add property sets to each entity
    result = []
    for e in entities:
        space_info = parser.get_info(e, recursive=False)
        properties = parser.get_property_sets(e)
        result.append({
            'id': space_info.get('id'),
            'properties': properties
        })
    
    attribute_names_set = set()
    for entity in entities:
        attribute_names_set.update(entity.__dict__.keys())
    filter_properties = [x for x in filter_dict if x['property_name'] not in attribute_names_set]
    
    # choose appropriate filter properties 
    property_names = parser.get_property_names(entity_type)
    for prop in filter_properties:
        if prop['property_name'] not in property_names:
            # Find the first matching property name
            matching_property = next((p for p in property_names if p.endswith(prop['property_name'])), None)
            if matching_property:
                prop['property_name'] = matching_property
            else:
                # If no match found, log a warning and skip this property
                print(f"Warning: Property '{prop['property_name']}' not found in entity type '{entity_type}'. Skipping.")
    
    if filter_properties:
        # Filter by specific properties
        for prop in filter_properties:
            result = parser.filter_by_property(result, filter_dict_entry=prop)

    aggregation_results = {}
    if attribute and aggregation and aggregation.lower() != 'count':
        attribute = "properties." + next((p for p in property_names if p.endswith(attribute)), None)
        aggregation_results = compute_aggregated_results(result, attribute)
    amount = len(result)
    
    test_cases.append({
        'instruction': question,
        'amount': amount,
        'result': result,
        'aggregations': aggregation_results
    })

with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
    json.dump({'test_cases': test_cases}, f, indent=2, ensure_ascii=False)
