import ifcopenshell


class IfcParserFileNotFoundError(FileNotFoundError):
    def __init__(self, file_path: str, message: str):
        self.file_path = file_path
        self.message = message
        super().__init__(f"File could not be found at {file_path}: {message}")

    def __str__(self):
        return f"File could not be found at {self.file_path}: {self.message}"

class IfcParserPermissionError(PermissionError):
    pass

class IfcParserInitializationError(Exception):
    pass

class IfcParserEntityNotFoundError(Exception):
    def __init__(self, entity_id: int, message: str):
        self.entity_id = entity_id
        self.message = message
        super().__init__(f"Entity with ID {entity_id} not found: {message}")

    def __str__(self):
        return f"Entity with ID {self.entity_id} not found: {self.message}"

class IfcParserEntityInfoError(Exception):
    def __init__(self, entity: ifcopenshell.entity_instance, message: str):
        self.entity = entity
        self.message = message
        super().__init__(f"Error getting info for entity {entity}: {message}")

    def __str__(self):
        return f"Error getting info for entity {self.entity_id}: {self.message}"

class IfcParserPropertyNotFoundError(Exception):
    pass    