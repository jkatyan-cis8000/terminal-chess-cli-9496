"""Chess board representation and piece classes."""

from enum import Enum
from typing import Optional, List, Tuple
import copy

class PieceType(Enum):
    PAWN = 'p'
    KNIGHT = 'n'
    BISHOP = 'b'
    ROOK = 'r'
    QUEEN = 'q'
    KING = 'k'

class Color(Enum):
    WHITE = 'w'
    BLACK = 'b'

class Piece:
    """Represents a chess piece."""
    
    def __init__(self, piece_type: PieceType, color: Color):
        self.piece_type = piece_type
        self.color = color
        self.has_moved = False
    
    def __repr__(self) -> str:
        return f"{self.color.value.upper()}{self.piece_type.value.upper()}"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Piece):
            return False
        return self.piece_type == other.piece_type and self.color == other.color
    
    def copy(self) -> 'Piece':
        return copy.deepcopy(self)

class Board:
    """Represents an 8x8 chess board."""
    
    def __init__(self):
        self.board: List[List[Optional[Piece]]] = [[None for _ in range(8)] for _ in range(8)]
        self._setup_initial_position()
    
    def _setup_initial_position(self):
        """Set up pieces in their initial positions."""
        # Set up pawns
        for col in range(8):
            self.board[1][col] = Piece(PieceType.PAWN, Color.BLACK)  # Rank 7 (black pawns)
            self.board[6][col] = Piece(PieceType.PAWN, Color.WHITE)  # Rank 2 (white pawns)
        
        # Set up other pieces
        back_row_pieces = [
            PieceType.ROOK, PieceType.KNIGHT, PieceType.BISHOP, PieceType.QUEEN,
            PieceType.KING, PieceType.BISHOP, PieceType.KNIGHT, PieceType.ROOK
        ]
        
        for col, piece_type in enumerate(back_row_pieces):
            self.board[0][col] = Piece(piece_type, Color.BLACK)
            self.board[7][col] = Piece(piece_type, Color.WHITE)
    
    def get(self, row: int, col: int) -> Optional[Piece]:
        """Get piece at position (row, col)."""
        if 0 <= row < 8 and 0 <= col < 8:
            return self.board[row][col]
        return None
    
    def set(self, row: int, col: int, piece: Optional[Piece]):
        """Set piece at position (row, col)."""
        if 0 <= row < 8 and 0 <= col < 8:
            self.board[row][col] = piece
    
    def remove(self, row: int, col: int) -> Optional[Piece]:
        """Remove and return piece at position (row, col)."""
        piece = self.get(row, col)
        self.board[row][col] = None
        return piece
    
    def copy(self) -> 'Board':
        """Create a deep copy of the board."""
        new_board = Board.__new__(Board)
        new_board.board = []
        for row in self.board:
            new_row = []
            for piece in row:
                new_row.append(piece.copy() if piece else None)
            new_board.board.append(new_row)
        return new_board
    
    def find_king(self, color: Color) -> Optional[Tuple[int, int]]:
        """Find the king's position for the given color."""
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece and piece.piece_type == PieceType.KING and piece.color == color:
                    return (row, col)
        return None
    
    def to_fen_row(self, row: int) -> str:
        """Convert a board row to FEN notation."""
        fen = ""
        empty = 0
        for piece in self.board[row]:
            if piece is None:
                empty += 1
            else:
                if empty > 0:
                    fen += str(empty)
                    empty = 0
                char = piece.piece_type.value.upper() if piece.color == Color.WHITE else piece.piece_type.value
                fen += char
        if empty > 0:
            fen += str(empty)
        return fen
    
    def __repr__(self) -> str:
        """Return string representation of the board."""
        rows = []
        for row in range(7, -1, -1):
            row_str = ""
            for col in range(8):
                piece = self.board[row][col]
                if piece:
                    char = piece.piece_type.value.upper() if piece.color == Color.WHITE else piece.piece_type.value
                    row_str += char
                else:
                    row_str += "."
            rows.append(row_str)
        return "\n".join(rows)


def parse_position(pos: str) -> Optional[Tuple[int, int]]:
    """Parse a position like 'e4' to (row, col) coordinates."""
    if len(pos) != 2:
        return None
    col_char = pos[0].lower()
    row_char = pos[1]
    
    if col_char < 'a' or col_char > 'h':
        return None
    if row_char < '1' or row_char > '8':
        return None
    
    col = ord(col_char) - ord('a')
    row = int(row_char) - 1
    return (row, col)


def format_position(row: int, col: int) -> str:
    """Convert (row, col) to position string like 'e4'."""
    col_char = chr(ord('a') + col)
    row_char = str(8 - row)
    return f"{col_char}{row_char}"
