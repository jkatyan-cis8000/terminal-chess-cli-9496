"""Move validation including castling, en passant, and pawn promotion."""

from board import Board, Piece, PieceType, Color, parse_position, format_position
from typing import List, Tuple, Optional, Set

class Move:
    """Represents a chess move."""
    
    def __init__(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int],
                 piece: Piece, captured: Optional[Piece] = None,
                 is_castling: bool = False, is_en_passant: bool = False,
                 promotion: Optional[PieceType] = None):
        self.from_pos = from_pos
        self.to_pos = to_pos
        self.piece = piece
        self.captured = captured
        self.is_castling = is_castling
        self.is_en_passant = is_en_passant
        self.promotion = promotion
    
    def __repr__(self) -> str:
        return f"{self.piece} {format_position(*self.from_pos)} -> {format_position(*self.to_pos)}"

class MoveValidator:
    def __init__(self, board: Board):
        self.board = board
    
    def is_valid_move(self, from_row: int, from_col: int, to_row: int, to_col: int,
                      player_color: Color, en_passant_target: Optional[Tuple[int, int]] = None) -> Optional[Move]:
        """Validate if a move is legal for the given player."""
        piece = self.board.get(from_row, from_col)
        
        if piece is None:
            return None
        if piece.color != player_color:
            return None
        
        # Basic direction validation
        if not self._is_direction_valid(piece, from_row, from_col, to_row, to_col):
            return None
        
        # Check if path is clear (except for knight and pawn captures)
        if not self._is_path_clear(from_row, from_col, to_row, to_col):
            return None
        
        # Get destination piece
        dest_piece = self.board.get(to_row, to_col)
        
        # Check capture rules
        if dest_piece:
            if dest_piece.color == player_color:
                return None  # Can't capture own piece
            # Check if this is a valid capture for this piece type
            if not self._is_valid_capture(piece, from_row, from_col, to_row, to_col, dest_piece):
                return None
        
        # Create move object
        captured = dest_piece
        is_castling = self._is_castling_move(piece, from_row, from_col, to_row, to_col)
        is_en_passant = self._is_en_passant_move(piece, from_row, from_col, to_row, to_col, en_passant_target)
        
        # Check for promotion
        promotion = None
        if piece.piece_type == PieceType.PAWN and (to_row == 0 or to_row == 7):
            promotion = PieceType.QUEEN  # Default to queen
        
        return Move(
            from_pos=(from_row, from_col),
            to_pos=(to_row, to_col),
            piece=piece,
            captured=captured,
            is_castling=is_castling,
            is_en_passant=is_en_passant,
            promotion=promotion
        )
    
    def _is_direction_valid(self, piece: Piece, from_row: int, from_col: int,
                           to_row: int, to_col: int) -> bool:
        """Check if the move direction is valid for the piece type."""
        row_diff = to_row - from_row
        col_diff = to_col - from_col
        
        if piece.piece_type == PieceType.PAWN:
            direction = 1 if piece.color == Color.BLACK else -1
            if col_diff == 0:  # Move forward
                if row_diff == direction:
                    return self.board.get(to_row, to_col) is None
                if row_diff == 2 * direction and not piece.has_moved:
                    # Check path is clear
                    if self.board.get(from_row + direction, from_col) is not None:
                        return False
                    return self.board.get(to_row, to_col) is None
                return False
            elif abs(col_diff) == 1:  # Capture diagonally
                if row_diff == direction:
                    dest = self.board.get(to_row, to_col)
                    return dest is not None and dest.color != piece.color
                return False
            return False
        
        elif piece.piece_type == PieceType.KNIGHT:
            row_abs = abs(row_diff)
            col_abs = abs(col_diff)
            return (row_abs == 2 and col_abs == 1) or (row_abs == 1 and col_abs == 2)
        
        elif piece.piece_type == PieceType.BISHOP:
            if abs(row_diff) != abs(col_diff):
                return False
            return True
        
        elif piece.piece_type == PieceType.ROOK:
            if row_diff != 0 and col_diff != 0:
                return False
            return True
        
        elif piece.piece_type == PieceType.QUEEN:
            if row_diff != 0 and col_diff != 0 and abs(row_diff) != abs(col_diff):
                return False
            return True
        
        elif piece.piece_type == PieceType.KING:
            # Normal move: 1 square in any direction
            if abs(row_diff) <= 1 and abs(col_diff) <= 1:
                return True
            # Castling: 2 columns horizontally, same row
            if row_diff == 0 and abs(col_diff) == 2:
                return True
            return False
        
        return False
    
    def _is_path_clear(self, from_row: int, from_col: int, to_row: int, to_col: int) -> bool:
        """Check if the path between two squares is clear."""
        row_diff = to_row - from_row
        col_diff = to_col - from_col
        
        # Knight jumps, so no path check needed
        if abs(row_diff) == 2 and abs(col_diff) == 1 or abs(row_diff) == 1 and abs(col_diff) == 2:
            return True
        
        # King moves (non-castling)
        if abs(row_diff) <= 1 and abs(col_diff) <= 1:
            return True
        
        # Check each square along the path
        row_step = 0 if row_diff == 0 else (1 if row_diff > 0 else -1)
        col_step = 0 if col_diff == 0 else (1 if col_diff > 0 else -1)
        
        current_row, current_col = from_row + row_step, from_col + col_step
        while (current_row, current_col) != (to_row, to_col):
            if self.board.get(current_row, current_col) is not None:
                return False
            current_row += row_step
            current_col += col_step
        
        return True
    
    def _is_valid_capture(self, piece: Piece, from_row: int, from_col: int,
                         to_row: int, to_col: int, dest_piece: Piece) -> bool:
        """Check if this is a valid capture move."""
        if piece.piece_type == PieceType.PAWN:
            return abs(to_col - from_col) == 1 and to_row != from_row
        return True
    
    def _is_castling_move(self, piece: Piece, from_row: int, from_col: int,
                         to_row: int, to_col: int) -> bool:
        """Check if this is a castling move."""
        if piece.piece_type != PieceType.KING:
            return False
        if piece.has_moved:
            return False
        if from_row != to_row or abs(to_col - from_col) != 2:
            return False
        
        # Check rook
        if to_col > from_col:  # Kingside
            rook = self.board.get(from_row, 7)
            if rook is None or rook.piece_type != PieceType.ROOK or rook.has_moved:
                return False
        else:  # Queenside
            rook = self.board.get(from_row, 0)
            if rook is None or rook.piece_type != PieceType.ROOK or rook.has_moved:
                return False
        
        return True
    
    def _is_en_passant_move(self, piece: Piece, from_row: int, from_col: int,
                           to_row: int, to_col: int,
                           en_passant_target: Optional[Tuple[int, int]]) -> bool:
        """Check if this is an en passant move."""
        if piece.piece_type != PieceType.PAWN:
            return False
        if abs(to_col - from_col) != 1 or to_row == from_row:
            return False
        if en_passant_target is None:
            return False
        return (to_row, to_col) == en_passant_target
    
    def get_legal_moves(self, from_row: int, from_col: int,
                       player_color: Color,
                       en_passant_target: Optional[Tuple[int, int]] = None) -> List[Move]:
        """Get all legal moves for a piece at the given position."""
        moves = []
        
        for to_row in range(8):
            for to_col in range(8):
                move = self.is_valid_move(from_row, from_col, to_row, to_col,
                                         player_color, en_passant_target)
                if move:
                    moves.append(move)
        
        return moves
    
    def is_square_attacked(self, row: int, col: int, by_color: Color,
                          board: Optional[Board] = None) -> bool:
        """Check if a square is attacked by any piece of the given color."""
        check_board = board if board is not None else self.board
        
        for r in range(8):
            for c in range(8):
                piece = check_board.get(r, c)
                if piece and piece.color == by_color:
                    if self._can_attack(piece, r, c, row, col, check_board):
                        return True
        return False
    
    def _can_attack(self, piece: Piece, from_row: int, from_col: int,
                   to_row: int, to_col: int, board: Board) -> bool:
        """Check if a piece can attack a square."""
        if piece.piece_type == PieceType.PAWN:
            direction = 1 if piece.color == Color.BLACK else -1
            return (to_row == from_row + direction and 
                    abs(to_col - from_col) == 1)
        
        elif piece.piece_type == PieceType.KNIGHT:
            row_diff = abs(to_row - from_row)
            col_diff = abs(to_col - from_col)
            return (row_diff == 2 and col_diff == 1) or (row_diff == 1 and col_diff == 2)
        
        elif piece.piece_type == PieceType.BISHOP:
            if abs(to_row - from_row) != abs(to_col - from_col):
                return False
            return self._is_path_clear(from_row, from_col, to_row, to_col)
        
        elif piece.piece_type == PieceType.ROOK:
            if to_row != from_row and to_col != from_col:
                return False
            return self._is_path_clear(from_row, from_col, to_row, to_col)
        
        elif piece.piece_type == PieceType.QUEEN:
            if (to_row != from_row and to_col != from_col and 
                abs(to_row - from_row) != abs(to_col - from_col)):
                return False
            return self._is_path_clear(from_row, from_col, to_row, to_col)
        
        elif piece.piece_type == PieceType.KING:
            return abs(to_row - from_row) <= 1 and abs(to_col - from_col) <= 1
        
        return False
