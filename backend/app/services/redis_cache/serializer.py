"""
Cache serialization utilities.
"""

import json
import pickle
from typing import Any, Union


class CacheSerializer:
    """Serialize/deserialize cache values"""
    
    @staticmethod
    def serialize(value: Any, use_json: bool = True) -> Union[str, bytes]:
        """Serialize value for caching"""
        if use_json:
            return json.dumps(value)
        return pickle.dumps(value)
    
    @staticmethod
    def deserialize(data: Union[str, bytes], use_json: bool = True) -> Any:
        """Deserialize cached value"""
        if use_json:
            return json.loads(data)
        return pickle.loads(data)
