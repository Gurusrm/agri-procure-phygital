from enum import Enum, auto

class TokenType(Enum):
    DEFINE = auto()
    PERSONA = auto()
    TASK = auto()
    CONTEXT = auto()
    CONSTRAINT = auto()
    OUTPUT = auto()
    STRING = auto()
    EOF = auto()

class Token:
    def __init__(self, type: TokenType, value: str, line: int, column: int):
        self.type = type
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type.name}, {repr(self.value)}, line={self.line}, col={self.column})"

class LexicalError(Exception):
    pass

class Lexer:
    def __init__(self, source_code: str):
        self.source = source_code
        self.pos = 0
        self.line = 1
        self.column = 1
        
        self.keywords = {
            "DEFINE": TokenType.DEFINE,
            "PERSONA": TokenType.PERSONA,
            "TASK": TokenType.TASK,
            "CONTEXT": TokenType.CONTEXT,
            "CONSTRAINT": TokenType.CONSTRAINT,
            "OUTPUT": TokenType.OUTPUT
        }

    def _advance(self):
        if self.pos < len(self.source):
            if self.source[self.pos] == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
            self.pos += 1

    def _peek(self) -> str:
        if self.pos < len(self.source):
            return self.source[self.pos]
        return ""

    def _skip_whitespace_and_comments(self):
        while self._peek():
            c = self._peek()
            if c.isspace():
                self._advance()
            elif c == '#':
                # Skip comments
                while self._peek() and self._peek() != '\n':
                    self._advance()
            else:
                break

    def get_next_token(self) -> Token:
        self._skip_whitespace_and_comments()

        if self.pos >= len(self.source):
            return Token(TokenType.EOF, "", self.line, self.column)

        start_column = self.column
        c = self._peek()

        if c.isalpha():
            return self._scan_identifier_or_keyword()
        elif c == '"':
            return self._scan_string()
        else:
            raise LexicalError(f"Unexpected character '{c}' at line {self.line}, column {self.column}")

    def _scan_identifier_or_keyword(self) -> Token:
        start_col = self.column
        val = ""
        while self._peek() and (self._peek().isalnum() or self._peek() == '_'):
            val += self._peek()
            self._advance()
            
        token_type = self.keywords.get(val)
        if not token_type:
            raise LexicalError(f"Unknown keyword '{val}' at line {self.line}, column {start_col}")
            
        return Token(token_type, val, self.line, start_col)

    def _scan_string(self) -> Token:
        start_col = self.column
        start_line = self.line
        self._advance() # skip opening quote
        val = ""
        
        while self._peek() and self._peek() != '"':
            if self._peek() == '\\':
                self._advance()
                if self._peek() == 'n':
                    val += '\n'
                elif self._peek() == '"':
                    val += '"'
                elif self._peek() == '\\':
                    val += '\\'
                else:
                    val += '\\' + self._peek()
                self._advance()
            else:
                val += self._peek()
                self._advance()
                
        if self._peek() != '"':
            raise LexicalError(f"Unterminated string literal starting at line {start_line}, column {start_col}")
            
        self._advance() # skip closing quote
        return Token(TokenType.STRING, val, start_line, start_col)

    def tokenize(self) -> list[Token]:
        tokens = []
        while True:
            tok = self.get_next_token()
            tokens.append(tok)
            if tok.type == TokenType.EOF:
                break
        return tokens
