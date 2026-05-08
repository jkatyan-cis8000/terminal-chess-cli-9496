"""Game state management including turn management, move history, and game status."""

from board import Board, Piece, PieceType, Color, format_position
from moves import MoveValidator, Move
from rules import GameRules, parse_move_input
from typing import List, Tuple, Optional

class GameState:
    """Manages the complete game state."""
    
    def __init__(self):
        self.board = Board()
        self.current_turn = Color.WHITE
        self.move_history: List[Move] = []
        self.castling_rights = {
            Color.WHITE: {'kingside': True, 'queenside': True},
            Color.BLACK: {'kingside': True, 'queenside': True}
        }
        self.en_passant_target: Optional[Tuple[int, int]] = None
        self.game_rules = GameRules(self.board)
        self.is_game_over = False
        self.result: Optional[str] = None
        self.check: Optional[Color] = None
    
    def copy(self) -> 'GameState':
        """Create a deep copy of the game state."""
        new_state = GameState.__new__(GameState)
        new_state.board = self.board.copy()
        new_state.current_turn = self.current_turn
        new_state.move_history = list(self.move_history)
        new_state.castling_rights = {
            color: {'kingside': rights['kingside'], 'queenside': rights['queenside']}
            for color, rights in self.castling_rights.items()
        }
        new_state.en_passant_target = self.en_passant_target
        new_state.game_rules = GameRules(new_state.board)
        new_state.is_game_over = self.is_game_over
        new_state.result = self.result
        new_state.check = self.check
        return new_state
    
    def make_move(self, move: Move) -> bool:
        """Execute a move and update game state."""
        # Validate the move
        if not self._validate_move(move):
            return False
        
        # Execute the move
        from_row, from_col = move.from_pos
        to_row, to_col = move.to_pos
        
        # Handle castling
        if move.is_castling:
            self._execute_castling(move)
        # Handle en passant
        elif move.is_en_passant:
            self._execute_en_passant(move)
        else:
            # Regular move
            piece = self.board.remove(from_row, from_col)
            self.board.set(to_row, to_col, piece)
            piece.has_moved = True
        
        # Update en passant target
        self._update_en_passant_target(move)
        
        # Update castling rights
        self._update_castling_rights(move)
        
        # Handle pawn promotion
        if move.promotion:
            self._handle_promotion(move)
        
        # Add to move history
        self.move_history.append(move)
        
        # Update turn
        self.current_turn = Color.BLACK if self.current_turn == Color.WHITE else Color.WHITE
        
        # Update game state
        self._update_game_status()
        
        return True
    
    def _validate_move(self, move: Move) -> bool:
        """Validate a move before executing."""
        # Check if piece belongs to current player
        if move.piece.color != self.current_turn:
            return False
        
        # Check if move is valid
        temp_state = self.copy()
        temp_move = Move(
            from_pos=move.from_pos,
            to_pos=move.to_pos,
            piece=move.piece,
            captured=move.captured,
            is_castling=move.is_castling,
            is_en_passant=move.is_en_passant,
            promotion=move.promotion
        )
        
        if not temp_state._execute_move_validation(temp_move):
            return False
        
        # Check if move leaves king in check
        temp_state.board.set(move.to_pos[0], move.to_pos[1], temp_state.board.remove(move.from_pos[0], move.from_pos[1]))
        
        # For en passant, also remove the captured pawn
        if move.is_en_passant:
            temp_state.board.set(move.from_pos[0], move.to_pos[1], None)
        
        if temp_state.game_rules.is_in_check(self.current_turn):
            return False
        
        return True
    
    def _execute_move_validation(self, move: Move) -> bool:
        """Execute move validation logic."""
        validator = MoveValidator(self.board)
        en_passant_target = self.en_passant_target
        
        # For en passant, we need to simulate the board state
        temp_board = self.board.copy()
        from_row, from_col = move.from_pos
        to_row, to_col = move.to_pos
        
        # For en passant, the captured pawn is on a different square
        if move.is_en_passant:
            temp_board.set(from_row, to_col, None)
        
        # Create a temporary piece with the same properties but without has_moved
        # to properly validate pawn double moves
        piece = temp_board.get(from_row, from_col)
        if piece is None:
            return False
        
        # Check if the move is valid for the piece type (without moving first)
        validator.board = temp_board
        
        # For pawn double move validation, temporarily clear has_moved
        original_has_moved = piece.has_moved
        if piece.piece_type == PieceType.PAWN and not piece.has_moved:
            piece.has_moved = False
        
        move_check = validator.is_valid_move(
            from_row, from_col, to_row, to_col, self.current_turn, en_passant_target
        )
        
        # Restore has_moved status
        if piece.piece_type == PieceType.PAWN:
            piece.has_moved = original_has_moved
        
        return move_check is not None
    
    def _execute_castling(self, move: Move):
        """Execute a castling move."""
        from_row, from_col = move.from_pos
        to_row, to_col = move.to_pos
        
        # Move the king
        piece = self.board.remove(from_row, from_col)
        piece.has_moved = True
        self.board.set(to_row, to_col, piece)
        
        # Move the rook
        if to_col > from_col:  # Kingside
            rook = self.board.remove(from_row, 7)
            self.board.set(from_row, 5, rook)
        else:  # Queenside
            rook = self.board.remove(from_row, 0)
            self.board.set(from_row, 3, rook)
    
    def _execute_en_passant(self, move: Move):
        """Execute an en passant move."""
        from_row, from_col = move.from_pos
        to_row, to_col = move.to_pos
        
        # Move the pawn
        piece = self.board.remove(from_row, from_col)
        piece.has_moved = True
        self.board.set(to_row, to_col, piece)
        
        # Remove the captured pawn
        self.board.remove(from_row, to_col)
    
    def _update_en_passant_target(self, move: Move):
        """Update the en passant target square."""
        piece = move.piece
        from_row, from_col = move.from_pos
        to_row, to_col = move.to_pos
        
        # Check if this is a double pawn move
        if piece.piece_type == PieceType.PAWN and abs(to_row - from_row) == 2:
            # Set en passant target to the square passed over
            ep_row = (from_row + to_row) // 2
            self.en_passant_target = (ep_row, from_col)
        else:
            self.en_passant_target = None
    
    def _update_castling_rights(self, move: Move):
        """Update castling rights after a move."""
        piece = move.piece
        from_row, from_col = move.from_pos
        
        if piece.piece_type == PieceType.KING:
            self.castling_rights[piece.color]['kingside'] = False
            self.castling_rights[piece.color]['queenside'] = False
        elif piece.piece_type == PieceType.ROOK:
            if from_col == 0:
                self.castling_rights[piece.color]['queenside'] = False
            elif from_col == 7:
                self.castling_rights[piece.color]['kingside'] = False
        
        # Check if rook was captured
        if move.captured and move.captured.piece_type == PieceType.ROOK:
            captured_row, captured_col = move.to_pos
            if captured_col == 0:
                self.castling_rights[move.captured.color]['queenside'] = False
            elif captured_col == 7:
                self.castling_rights[move.captured.color]['kingside'] = False
    
    def _handle_promotion(self, move: Move):
        """Handle pawn promotion."""
        to_row, to_col = move.to_pos
        piece = self.board.get(to_row, to_col)
        
        if piece and piece.piece_type == PieceType.PAWN:
            new_piece = Piece(move.promotion, piece.color)
            new_piece.has_moved = True
            self.board.set(to_row, to_col, new_piece)
    
    def _update_game_status(self):
        """Update game status after a move."""
        # Check if the opponent is in check
        opponent_color = Color.BLACK if self.current_turn == Color.WHITE else Color.WHITE
        self.check = opponent_color if self.game_rules.is_in_check(opponent_color) else None
        
        # Check for game over
        is_over, result = self.game_rules.is_game_over(opponent_color, self.en_passant_target)
        if is_over:
            self.is_game_over = True
            self.result = result
    
    def get_valid_moves_for_piece(self, row: int, col: int) -> List[Tuple[int, int]]:
        """Get all valid moves for a piece at the given position."""
        piece = self.board.get(row, col)
        if piece is None or piece.color != self.current_turn:
            return []
        
        moves = []
        for to_row in range(8):
            for to_col in range(8):
                move = Move(
                    from_pos=(row, col),
                    to_pos=(to_row, to_col),
                    piece=piece
                )
                if self._validate_move(move):
                    moves.append((to_row, to_col))
        
        return moves
    
    def get_all_valid_moves(self) -> List[Tuple[int, int, int, int]]:
        """Get all valid moves for the current player."""
        moves = []
        for row in range(8):
            for col in range(8):
                piece = self.board.get(row, col)
                if piece and piece.color == self.current_turn:
                    for to_row in range(8):
                        for to_col in range(8):
                            move = Move(
                                from_pos=(row, col),
                                to_pos=(to_row, to_col),
                                piece=piece
                            )
                            if self._validate_move(move):
                                moves.append((row, col, to_row, to_col))
        return moves
    
    def get_fen(self) -> str:
        """Get the FEN string representation of the current position."""
        # Board position
        rows = []
        for row in range(7, -1, -1):
            fen_row = ""
            empty = 0
            for col in range(8):
                piece = self.board.get(row, col)
                if piece:
                    if empty > 0:
                        fen_row += str(empty)
                        empty = 0
                    char = piece.piece_type.value.upper() if piece.color == Color.WHITE else piece.piece_type.value
                    fen_row += char
                else:
                    empty += 1
            if empty > 0:
                fen_row += str(empty)
            rows.append(fen_row)
        position = "/".join(rows)
        
        # Active color
        active = "w" if self.current_turn == Color.WHITE else "b"
        
        # Castling availability
        castling = ""
        if self.castling_rights[Color.WHITE]['kingside']:
            castling += "K"
        if self.castling_rights[Color.WHITE]['queenside']:
            castling += "Q"
        if self.castling_rights[Color.BLACK]['kingside']:
            castling += "k"
        if self.castling_rights[Color.BLACK]['queenside']:
            castling += "q"
        if not castling:
            castling = "-"
        
        # En passant target
        if self.en_passant_target:
            ep = format_position(self.en_passant_target[0], self.en_passant_target[1])
        else:
            ep = "-"
        
        return f"{position} {active} {castling} {ep} 0 1"


def format_move_notation(from_row: int, from_col: int, to_row: int, to_col: int,
                        piece: Piece, captured: Optional[Piece] = None,
                        is_castling: bool = False, promotion: Optional[PieceType] = None) -> str:
    """Format a move as a standard chess notation string."""
    if is_castling:
        if to_col > from_col:
            return "O-O"  # Kingside
        else:
            return "O-O-O"  # Queenside
    
    notation = ""
    
    # Piece letter (except pawn)
    if piece.piece_type != PieceType.PAWN:
        notation += piece.piece_type.value.upper()
    
    # Capture
    if captured:
        if piece.piece_type == PieceType.PAWN:
            notation += format_position(from_row, from_col)[0]
        notation += "x"
    
    # Destination
    notation += format_position(to_row, to_col)
    
    # Promotion
    if promotion:
        notation += "=" + promotion.value.upper()
    
    return notation
