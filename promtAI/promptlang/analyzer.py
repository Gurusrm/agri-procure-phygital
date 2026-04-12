from promptlang.parser import ProgramNode

class SemanticError(Exception):
    pass

class SemanticAnalyzer:
    def __init__(self, ast: ProgramNode):
        self.ast = ast
        
    def analyze(self):
        """
        Traverses the AST and validates semantics.
        Rules:
        - No duplicate property definitions.
        """
        seen_properties = set()
        
        for stmt in self.ast.statements:
            prop = stmt.property_type
            if prop in seen_properties:
                raise SemanticError(f"Duplicate definition found for '{prop}'.")
            seen_properties.add(prop)
            
        return True
