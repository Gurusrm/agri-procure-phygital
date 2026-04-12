from typing import List
from promptlang.lexer import Token, TokenType

class ASTNode:
    pass

class StatementNode(ASTNode):
    def __init__(self, property_type: str, value: str):
        self.property_type = property_type
        self.value = value

    def __repr__(self):
        return f"Statement({self.property_type}={repr(self.value)})"

class ProgramNode(ASTNode):
    def __init__(self, statements: List[StatementNode]):
        self.statements = statements

    def __repr__(self):
        return f"Program(statements={self.statements})"

class SyntaxErrorCustom(Exception):
    pass

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    def _peek(self) -> Token:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1] # Return EOF token

    def _advance(self) -> Token:
        tok = self._peek()
        if self.pos < len(self.tokens):
            self.pos += 1
        return tok

    def _match(self, expected_type: TokenType) -> Token:
        tok = self._peek()
        if tok.type == expected_type:
            return self._advance()
        raise SyntaxErrorCustom(f"Expected {expected_type.name} but got {tok.type.name} '{tok.value}' at line {tok.line}, column {tok.column}")

    def parse(self) -> ProgramNode:
        statements = []
        while self._peek().type != TokenType.EOF:
            stmt = self.parse_statement()
            statements.append(stmt)
        return ProgramNode(statements)

    def parse_statement(self) -> StatementNode:
        # A statement always begins with DEFINE
        define_tok = self._match(TokenType.DEFINE)
        
        # Next should be a keyword like PERSONA, TASK, etc.
        prop_tok = self._advance()
        valid_props = {
            TokenType.PERSONA, TokenType.TASK, TokenType.CONTEXT, 
            TokenType.CONSTRAINT, TokenType.OUTPUT
        }
        
        if prop_tok.type not in valid_props:
            raise SyntaxErrorCustom(f"Expected property keyword (PERSONA, TASK, etc.) after DEFINE, but got {prop_tok.type.name} at line {prop_tok.line}, column {prop_tok.column}")
            
        str_tok = self._match(TokenType.STRING)
        return StatementNode(prop_tok.type.name, str_tok.value)
