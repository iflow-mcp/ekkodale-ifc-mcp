from typing import List
import ifcopenshell
import ifcopenshell.util.element as element_util
import logging

import pandas as pd

from utils.exceptions import IfcParserEntityInfoError, IfcParserEntityNotFoundError, IfcParserFileNotFoundError, IfcParserInitializationError, IfcParserPermissionError, IfcParserPropertyNotFoundError
from utils.data_processing import df_to_dicts, df_to_entities, dicts_to_df, entities_to_df
from schemas.io_schemas import EntityPropertyDict, NumericalRangeFilterDict, FilterDict, SearchStringFilterDict, ValidValuesFilterDict 

logger = logging.getLogger(__name__)

class IfcParser():
    """Parser for IFC files using ifcopenshell."""
    PROPERTY_PREFIX = "properties."
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.ifc_file = self.load_file()

    def load_file(self) -> ifcopenshell.file:
        """Load the IFC file."""
        try:
            ifc_file = ifcopenshell.open(self.file_path)
            logger.info(f"Successfully loaded IFC file: {self.file_path}")
            return ifc_file
        except FileNotFoundError as e:
            logger.error(f"File could not be found at {self.file_path}: {e}")
            raise IfcParserFileNotFoundError(self.file_path, str(e))
        except PermissionError as e:
            logger.error(f"Access denied: {e}")
            raise IfcParserPermissionError(str(e))
        except Exception as e:
            logger.error(f"Error loading IFC file: {e}")
            raise IfcParserInitializationError(str(e))
    
    def get_entity_types(self) -> List[str]:
        unique_types = {element.is_a() for element in self.ifc_file}
        return sorted(unique_types)
        
    def get_entity(self, id: int) -> ifcopenshell.entity_instance:
        """Get a specific entity by its Id."""
        try:
            entity = self.ifc_file.by_id(id)
        except Exception as e:
            logger.warning(f"{e}: Entity with Id {id} not found.")
            raise IfcParserEntityNotFoundError(id, str(e))
        return entity

    def get_entities(self, entity_type: str, filter_dict: List[FilterDict] = []) -> List[ifcopenshell.entity_instance]:
        """Get all entities of a specific type, optionally filtered by attribute values."""
        entities = self.ifc_file.by_type(entity_type)
        logger.info(f"Found {len(entities)} entities of type {entity_type}.")
        
        if len(entities) == 0:
            return []

        if not filter_dict:
            return entities
        
         # filter filter_dict for attributes only
        attribute_names_set = set()
        for entity in entities:
            attribute_names_set.update(entity.__dict__.keys())
        filter_dict = [x for x in filter_dict if x['property_name'] in attribute_names_set]
                
        filtered = entities
        for filter_dict_entry in filter_dict:
            filtered = self._filter_by_attribute(filtered, filter_dict_entry)
        logger.info(f"Filtered down to {len(filtered)} entities of type {entity_type} with attributes {filter_dict}.")
        return filtered

    def get_property_names(self, entity_type: str) -> List[str]:
        """Get the property names for a specific entity type."""
        properties = []
        entities = self.ifc_file.by_type(entity_type)
        for entity in entities:
            psets = element_util.get_psets(entity)
            if psets:
                properties.append(psets)
        
        df = dicts_to_df(properties)
    
        return df.columns.tolist()
        
    
    def get_info(self, entity: ifcopenshell.entity_instance, recursive: bool = False) -> dict:
        """Get information about an entity, optionally recursively."""
        try:
            info = entity.get_info(recursive=recursive)
        except Exception as e:
            logger.error(f"Error getting info for entity {entity}: {e}")
            raise IfcParserEntityInfoError(entity, str(e))
        return info
    
    def get_property_sets(self, entity: ifcopenshell.entity_instance, relevant_properties: List[str] = []) -> dict:
        """Get property sets for a entity."""
        property_sets = element_util.get_psets(entity)
        if not relevant_properties:
            return property_sets
        
        # Filter properties
        df = dicts_to_df(property_sets)
        # keep columns that end with the filter properties
        keep_cols = [col for col in df.columns if any(col.endswith(prop) or col.startswith(prop) for prop in relevant_properties)]
        if relevant_properties and not keep_cols:
            logger.warning(f"No properties found matching filter: {relevant_properties}")
        df = df[keep_cols]
        
        if df.empty:
            logger.warning(f"No properties found for entity {entity.id()} of type {entity.is_a()}")
            return {}  
        
        return df.iloc[0].to_dict()
    
    def filter_by_property(self, result_entities: List[EntityPropertyDict], filter_dict_entry: FilterDict) -> List[EntityPropertyDict]:
        """Filter entities by a specific property value."""
        if len(result_entities) == 0: return []
        
        df = dicts_to_df(result_entities)

        filter_dict_entry['property_name'] = self.PROPERTY_PREFIX + filter_dict_entry['property_name']
        filtered = self._handle_filter_types(df, filter_dict_entry)

        return df_to_dicts(result_entities, filtered)

    def _filter_by_attribute(self, entities: List[ifcopenshell.entity_instance], filter_dict_entry: FilterDict) -> List[ifcopenshell.entity_instance]:
        """Filter entities by a specific attribute."""
        if len(entities) == 0: return []
        
        df = entities_to_df(entities)
        
        filtered_df = self._handle_filter_types(df, filter_dict_entry)

        return df_to_entities(entities, filtered_df)
    
    def _handle_filter_types(self, df: pd.DataFrame, filter_dict_entry: FilterDict) -> pd.DataFrame:
        """Handle different filter types and apply them to the DataFrame."""
        property_name = filter_dict_entry['property_name']
        if property_name not in df.columns:
            logger.warning(f"Property '{property_name}' not found in entities.")
            raise IfcParserPropertyNotFoundError(f"Property '{property_name}' not found in entities.")

        if NumericalRangeFilterDict.is_numerical_range(filter_dict_entry):
            return self._filter_by_numerical_range(df, property_name, filter_dict_entry)
        elif ValidValuesFilterDict.is_valid_values(filter_dict_entry):
            return self._filter_by_valid_values(df, property_name, filter_dict_entry)
        elif SearchStringFilterDict.is_search_string(filter_dict_entry):
            return self._filter_by_search_string(df, property_name, filter_dict_entry)
        else:
            return self._filter_by_attribute(df, filter_dict_entry)
    
    def _filter_by_numerical_range(self, df: pd.DataFrame, property_name: str, filter_dict_entry: NumericalRangeFilterDict) -> pd.DataFrame:
        """Filter DataFrame by a numerical range."""
        min_value = filter_dict_entry.get('min', -float('inf'))
        max_value = filter_dict_entry.get('max', float('inf'))
        
        if min_value > max_value:
            logger.error("min_value (%s) must be less than or equal to max_value (%s)", min_value, max_value)
            raise ValueError("min_value must be less than or equal to max_value")
        
        return df[(df[property_name] >= min_value) & (df[property_name] <= max_value)]

    def _filter_by_valid_values(self, df: pd.DataFrame, property_name: str, filter_dict_entry: ValidValuesFilterDict) -> pd.DataFrame:
        valid_values = filter_dict_entry['valid_values']
        return df[df[property_name].isin(valid_values)]
    
    def _filter_by_search_string(self, df: pd.DataFrame, property_name: str, filter_dict_entry) -> pd.DataFrame:
        valid_substring = filter_dict_entry['valid_substring']
        return df[df[property_name].str.contains(valid_substring, na=False)]

