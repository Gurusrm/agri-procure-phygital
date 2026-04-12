from promptlang.lexer import Lexer
from promptlang.parser import Parser
from promptlang.analyzer import SemanticAnalyzer
from promptlang.ir import IRGenerator
from promptlang.generator import CodeGenerator

class PromptCompiler:
    @staticmethod
    def compile(source_code: str) -> dict:
        """
        Executes the full 6-stage pipeline and returns the result wrapper.
        """
        try:
            # Stage 1: Lexical Analysis
            lexer = Lexer(source_code)
            tokens = lexer.tokenize()
            
            # Stage 2: Syntax Analysis (Parser)
            parser = Parser(tokens)
            ast = parser.parse()
            
            # Stage 3: Semantic Analysis
            analyzer = SemanticAnalyzer(ast)
            analyzer.analyze()
            
            # Stage 4: Intermediate Representation (IR)
            ir_gen = IRGenerator(ast)
            ir_dict = ir_gen.generate()
            ir_json = ir_gen.to_json()
            
            # Stage 5: Code Generation
            generator = CodeGenerator(ir_dict)
            final_prompt = generator.generate()
            
            return {
                "success": True,
                "output": final_prompt,
                "ir": ir_dict,
                "ir_json": ir_json,
                "tokens": [{"type": t.type.name, "value": t.value} for t in tokens]
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "type": type(e).__name__
            }
