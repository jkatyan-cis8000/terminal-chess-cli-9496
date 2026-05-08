"""Check and checkmate detection rules."""

from board import Board, Piece, PieceType, Color, parse_position
from moves import MoveValidator
from typing import List, Tuple, Optional

class GameRules:
    def __init__(self, board: Board):
        self.board = board
        self.validator = MoveValidator(board)
    
    def is_in_check(self, color: Color, board: Optional[Board] = None) -> bool:
        """Check if the king of the given color is in check."""
        check_board = board if board is not None else self.board
        king_pos = check_board.find_king(color)
        
        if king_pos is None:
            return False
        
        opponent_color = Color.BLACK if color == Color.WHITE else Color.WHITE
        return self.validator.is_square_attacked(king_pos[0], king_pos[1], opponent_color, check_board)
    
    def get_all_legal_moves(self, color: Color, en_passant_target: Optional[Tuple[int, int]] = None) -> List[Tuple[int, int, int, int]]:
        """Get all legal moves for a player."""
        legal_moves = []
        
        for from_row in range(8):
            for from_col in range(8):
                piece = self.board.get(from_row, from_col)
                if piece and piece.color == color:
                    for to_row in range(8):
                        for to_col in range(8):
                            move = self.validator.is_valid_move(
                                from_row, from_col, to_row, to_col, color, en_passant_target
                            )
                            if move:
                                # Check if move leaves king in check
                                temp_board = self.board.copy()
                                temp_board.set(to_row, to_col, temp_board.remove(from_row, from_col))
                                if not self.is_in_check(color, temp_board):
                                    legal_moves.append((from_row, from_col, to_row, to_col))
        
        return legal_moves
    
    def is_checkmate(self, color: Color, en_passant_target: Optional[Tuple[int, int]] = None) -> bool:
        """Check if the given color is in checkmate."""
        if not self.is_in_check(color):
            return False
        
        # If king is in check, check if there are any legal moves
        legal_moves = self.get_all_legal_moves(color, en_passant_target)
        return len(legal_moves) == 0
    
    def is_stalemate(self, color: Color, en_passant_target: Optional[Tuple[int, int]] = None) -> bool:
        """Check if the given color is in stalemate."""
        if self.is_in_check(color):
            return False
        
        # If king is not in check, check if there are any legal moves
        legal_moves = self.get_all_legal_moves(color, en_passant_target)
        return len(legal_moves) == 0
    
    def is_game_over(self, color: Color, en_passant_target: Optional[Tuple[int, int]] = None) -> Tuple[bool, Optional[str]]:
        """
        Check if the game is over.
        Returns (is_over, result) where result is 'checkmate', 'stalemate', or None.
        """
        if self.is_checkmate(color, en_passant_target):
            return (True, 'checkmate')
        
        if self.is_stalemate(color, en_passant_target):
            return (True, 'stalemate')
        
        return (False, None)
    
    def find_king(self, color: Color) -> Optional[Tuple[int, int]]:
        """Find the king's position for the given color."""
        return self.board.find_king(color)
    
    def get_pieces(self, color: Color, piece_type: Optional[PieceType] = None) -> List[Tuple[int, int, Piece]]:
        """Get all pieces of a given color and optionally type."""
        pieces = []
        for row in range(8):
            for col in range(8):
                piece = self.board.get(row, col)
                if piece and piece.color == color:
                    if piece_type is None or piece.piece_type == piece_type:
                        pieces.append((row, col, piece))
        return pieces
    
    def is_king_in_dangerous_check(self, color: Color) -> bool:
        """
        Check if the king is in dangerous check (attacked by multiple pieces).
        """
        king_pos = self.board.find_king(color)
        if king_pos is None:
            return False
        
        opponent_color = Color.BLACK if color == Color.WHITE else Color.WHITE
        attackers = self._get_attackers(king_pos[0], king_pos[1], opponent_color)
        return len(attackers) > 1
    
    def _get_attackers(self, row: int, col: int, by_color: Color) -> List[Tuple[int, int]]:
        """Get all attackers of a square."""
        attackers = []
        for r in range(8):
            for c in range(8):
                piece = self.board.get(r, c)
                if piece and piece.color == by_color:
                    if self.validator._can_attack(piece, r, c, row, col, self.board):
                        attackers.append((r, c))
        return attackers


def parse_move_input(move_str: str) -> Optional[Tuple[int, int, int, int]]:
    """
    Parse a move input string like 'e2e4' or 'e2 e4' into coordinates.
    Returns (from_row, from_col, to_row, to_col) or None if invalid.
    """
    # Remove spaces and convert to lowercase
    move_str = move_str.replace(' ', '').lower()
    
    if len(move_str) != 4:
        return None
    
    # Parse source and destination
    from_pos = move_str[:2]
    to_pos = move_str[2:]
    
    from_coord = parse_position(from_pos)
    to_coord = parse_position(to_pos)
    
    if from_coord is None or to_coord is None:
        return None
    
    return (from_coord[0], from_coord[1], to_coord[0], to_coord[1])
