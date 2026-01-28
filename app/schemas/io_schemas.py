from typing import Any, Dict, List, Union
from typing_extensions import NotRequired, TypedDict

class PropertyFilterDict(TypedDict):
    property_name: str

class NumericalRangeFilterDict(PropertyFilterDict):
    min: NotRequired[float]
    max: NotRequired[float]
    
    def is_numerical_range(self) -> bool:
        return 'min' in self or 'max' in self

class ValidValuesFilterDict(PropertyFilterDict):
    valid_values: List[Union[str, int, float]]
    
    def is_valid_values(self) -> bool:
        return 'valid_values' in self

class SearchStringFilterDict(PropertyFilterDict):
    valid_substring: str
    
    def is_search_string(self) -> bool:
        return 'valid_substring' in self

class FilterDict(PropertyFilterDict, total=False): 
    min: NotRequired[float] 
    max: NotRequired[float] 
    valid_values: List[Union[str, int, float]] 
    valid_substring: str

class EntityPropertyDict(TypedDict):
    id: int
    properties: Dict[str, Any]
    
class GetEntitiesResponse(TypedDict):
    entity_type: str
    count: int
    entities: List[dict]
    stats: NotRequired[Dict[str, Any]]
    
class GetPropertyNamesResponse(TypedDict):
    type: str
    property_names: List[str]
    