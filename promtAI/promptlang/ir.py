from promptlang.parser import ProgramNode
import json

class IRGenerator:
    def __init__(self, ast: ProgramNode):
        self.ast = ast

    def generate(self) -> dict:
        """
        Generates a clean JSON-style dictionary blueprint of the validated AST.
        """
        ir = {}
        for stmt in self.ast.statements:
            prop_key = stmt.property_type.lower()
            ir[prop_key] = stmt.value
            
        return ir
        
    def to_json(self) -> str:
        ir_dict = self.generate()
        return json.dumps(ir_dict, indent=4)
