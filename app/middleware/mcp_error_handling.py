from fastmcp.server.middleware.error_handling import ErrorHandlingMiddleware
from mcp import ErrorData, McpError
from utils.exceptions import (
    IfcParserFileNotFoundError,
    IfcParserPermissionError,
    IfcParserInitializationError,
    IfcParserEntityNotFoundError,
    IfcParserEntityInfoError,
    IfcParserPropertyNotFoundError,
)

class IfcMcpErrorHandlingMiddleware(ErrorHandlingMiddleware):
    SUGGESTIONS = {
        IfcParserFileNotFoundError: "Please verify that the file path is correct and the file exists in the specified location.",
        IfcParserPermissionError: "Please check the file permissions and ensure that the application has access to the file.",
        IfcParserInitializationError: "Please check the IFC file format and ensure it is valid.",
        IfcParserEntityNotFoundError: "Please verify that the entity ID exists in the IFC file.",
        IfcParserEntityInfoError: "Please verify that the entity ID exists in the IFC file.",
        IfcParserPropertyNotFoundError: "Please verify that the specified property exists in the IFC file.",
    }

    def _transform_error(self, exc):
        ifc_error_types = self.SUGGESTIONS.keys()
        causing_error = getattr(exc, '__cause__', None)
        error_type = type(causing_error)
        
        if error_type in ifc_error_types:
            return McpError(ErrorData(code=-32603, message=f"IFC Parsing error: {str(causing_error)}", data={"suggestion": self.SUGGESTIONS[error_type]}) )
       
        # Else call the base transformatiom
        return super()._transform_error(exc)