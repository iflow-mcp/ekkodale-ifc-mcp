
from typing import Dict, List, Union
import ifcopenshell
import pandas as pd
import logging

logger = logging.getLogger(__name__)

def sanitize_info(info: Dict[str, any]) -> Union[Dict[str, any],List[Dict[str, any]],str]:
    """Recursively sanitize the info dict for JSON serialization."""
    if isinstance(info, dict):
        return {k: sanitize_info(v) for k, v in info.items()}
    elif isinstance(info, list):
        return [sanitize_info(v) for v in info]
    elif hasattr(info, 'id') and callable(getattr(info, 'id', None)):
        # Likely an ifcopenshell entity instance
        return "#" + str(info.id())
    elif isinstance(info, (int, float, str, type(None), bool)):
        return info
    else:
        return str(info)

def dicts_to_df(result_entities: List[Dict[str, any]]) -> pd.DataFrame:
    """Convert a list of dictionaries to a pandas DataFrame."""
    df = pd.json_normalize(result_entities, sep='.')
    # Replace NaN with None for consistency
    df = df.where(pd.notnull(df), None)
        
    return df
    
def df_to_dicts(result_entities: List[Dict[str, any]], df: pd.DataFrame) -> List[Dict[str, any]]:
    """Filter result entities by matching id in a pandas DataFrame."""
    valid_ids = set(df['id'].dropna())
    return [entity for entity in result_entities if entity.get('id') in valid_ids]

def entities_to_df(entities: List[ifcopenshell.entity_instance]) -> pd.DataFrame:
    """Convert a list of ifcopenshell entities to a pandas DataFrame."""
    entities_dicts = [dict(entity.__dict__) for entity in entities]
    
    df = dicts_to_df(entities_dicts)
    
    return df   

def df_to_entities(entities: List[ifcopenshell.entity_instance], df: pd.DataFrame) -> List[ifcopenshell.entity_instance]:
    """Convert a pandas DataFrame back to a list of ifcopenshell entities."""
    valid_ids = set(df['id'].dropna())
    return [entity for entity in entities if entity.id() in valid_ids]

def compute_aggregated_results(result_entities: List[Dict[str, any]], property_name: str) -> Dict[str, float]:
    """Compute aggregated statistics for a specific property."""
    df = dicts_to_df(result_entities)

    # check if property contains numerical values
    try:
        float(df[property_name].sum())
    except Exception:
        return {
            "count": float(df[property_name].count()), # how many values not null
            "statistics": df[property_name].value_counts(dropna=False).to_dict() # for each data value: <data value name>:<#occurrences>
        }
    
    stats = {
        'sum': float(df[property_name].sum()),
        'mean': float(df[property_name].mean()),
        'min': float(df[property_name].min()),
        'max': float(df[property_name].max()),
        'count': float(df[property_name].count())
    }
        
    return stats