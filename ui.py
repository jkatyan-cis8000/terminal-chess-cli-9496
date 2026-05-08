"""Terminal UI and input parsing for chess game."""

from board import Board, Piece, PieceType, Color, format_position
from game import GameState, format_move_notation
from typing import Optional, List, Tuple

class TerminalUI:
    """Handles terminal display and user input."""
    
    # Unicode chess pieces
    PIECE_CHARS = {
        (PieceType.PAWN, Color.WHITE): '♙',
        (PieceType.PAWN, Color.BLACK): '♟',
        (PieceType.ROOK, Color.WHITE): '♖',
        (PieceType.ROOK, Color.BLACK): '♜',
        (PieceType.KNIGHT, Color.WHITE): '♘',
        (PieceType.KNIGHT, Color.BLACK): '♞',
        (PieceType.BISHOP, Color.WHITE): '♗',
        (PieceType.BISHOP, Color.BLACK): '♝',
        (PieceType.QUEEN, Color.WHITE): '♕',
        (PieceType.QUEEN, Color.BLACK): '♛',
        (PieceType.KING, Color.WHITE): '♔',
        (PieceType.KING, Color.BLACK): '♚',
    }
    
    def __init__(self, game_state: GameState):
        self.game_state = game_state
        self.last_move: Optional[Tuple[int, int, int, int]] = None
    
    def clear_screen(self):
        """Clear the terminal screen."""
        print("\033[2J\033[H", end="")
    
    def display_board(self):
        """Display the current board state."""
        board = self.game_state.board
        print("\n  a b c d e f g h")
        
        for row in range(7, -1, -1):
            print(f"{row + 1} ", end="")
            for col in range(8):
                piece = board.get(row, col)
                if piece:
                    char = self.PIECE_CHARS.get((piece.piece_type, piece.color))
                    if char:
                        print(f"{char} ", end="")
                    else:
                        print(f"{piece.piece_type.value.upper()} ", end="")
                else:
                    print(". ", end="")
            print(f"{row + 1}")
        
        print("  a b c d e f h")
        
        # Show game status
        self._display_status()
    
    def _display_status(self):
        """Display current game status."""
        turn_str = "White" if self.game_state.current_turn == Color.WHITE else "Black"
        print(f"\nTurn: {turn_str}")
        
        if self.game_state.is_game_over:
            if self.game_state.result == 'checkmate':
                winner = "Black" if self.game_state.current_turn == Color.WHITE else "White"
                print(f"Checkmate! {winner} wins!")
            elif self.game_state.result == 'stalemate':
                print("Stalemate! The game is a draw.")
        else:
            if self.game_state.check == Color.WHITE:
                print("White is in check!")
            elif self.game_state.check == Color.BLACK:
                print("Black is in check!")
        
        if self.last_move:
            from_pos = format_position(self.last_move[0], self.last_move[1])
            to_pos = format_position(self.last_move[2], self.last_move[3])
            print(f"Last move: {from_pos}{to_pos}")
    
    def display_move_history(self):
        """Display the move history."""
        moves = self.game_state.move_history
        if not moves:
            print("\nNo moves made yet.")
            return
        
        print("\nMove History:")
        print("-" * 50)
        
        for i, move in enumerate(moves):
            move_num = (i // 2) + 1
            if i % 2 == 0:  # White's move
                print(f"{move_num}. {format_move_notation(*move.from_pos, *move.to_pos, move.piece, move.captured, move.is_castling, move.promotion)}", end=" ")
            else:  # Black's move
                print(format_move_notation(*move.from_pos, *move.to_pos, move.piece, move.captured, move.is_castling, move.promotion))
        
        print()
    
    def get_user_input(self) -> Optional[str]:
        """Get user input from the terminal."""
        try:
            user_input = input("\nEnter move (e.g., e2e4, e7e8q for promotion, or 'quit' to exit): ").strip()
            return user_input.lower()
        except (EOFError, KeyboardInterrupt):
            return "quit"
    
    def parse_user_move(self, input_str: str) -> Optional[Tuple[int, int, int, int, Optional[PieceType]]]:
        """
        Parse user input into a move.
        Returns (from_row, from_col, to_row, to_col, promotion) or None if invalid.
        """
        if input_str in ['quit', 'q', 'exit', 'exit()']:
            return None
        
        # Remove spaces
        input_str = input_str.replace(' ', '')
        
        # Handle different input formats
        if len(input_str) == 4:
            # e2e4 format
            from_pos = input_str[:2]
            to_pos = input_str[2:]
            promotion = None
        elif len(input_str) == 5:
            # e2e4q format for promotion
            from_pos = input_str[:2]
            to_pos = input_str[2:4]
            promotion_str = input_str[4]
            promotion = self._parse_promotion(promotion_str)
        else:
            self._show_error("Invalid move format. Use e.g., e2e4 or e7e8q")
            return None
        
        # Parse positions
        from_coord = self._parse_position(from_pos)
        to_coord = self._parse_position(to_pos)
        
        if from_coord is None or to_coord is None:
            self._show_error("Invalid position format. Use coordinates like e2, e4")
            return None
        
        return (from_coord[0], from_coord[1], to_coord[0], to_coord[1], promotion)
    
    def _parse_position(self, pos: str) -> Optional[Tuple[int, int]]:
        """Parse a position string like 'e2' into (row, col)."""
        if len(pos) != 2:
            return None
        
        col_char = pos[0].lower()
        row_char = pos[1]
        
        if col_char not in 'abcdefgh':
            return None
        
        if row_char not in '12345678':
            return None
        
        col = ord(col_char) - ord('a')
        row = int(row_char) - 1
        
        return (row, col)
    
    def _parse_promotion(self, promo: str) -> Optional[PieceType]:
        """Parse a promotion character into a PieceType."""
        promo = promo.lower()
        if promo == 'q':
            return PieceType.QUEEN
        elif promo == 'r':
            return PieceType.ROOK
        elif promo == 'b':
            return PieceType.BISHOP
        elif promo == 'n':
            return PieceType.KNIGHT
        else:
            self._show_error("Invalid promotion type. Use q, r, b, or n")
            return None
    
    def _show_error(self, message: str):
        """Display an error message."""
        print(f"\nError: {message}")
    
    def display_valid_moves(self, row: int, col: int):
        """Display valid moves for a piece."""
        moves = self.game_state.get_valid_moves_for_piece(row, col)
        if not moves:
            print("No valid moves for this piece.")
            return
        
        move_strs = [format_position(r, c) for r, c in moves]
        print(f"Valid moves: {', '.join(move_strs)}")
    
    def ask_promotion(self) -> PieceType:
        """Prompt user for promotion choice."""
        print("\nChoose promotion (q=Queen, r=Rook, b=Bishop, n=Knight):")
        
        while True:
            choice = input("> ").strip().lower()
            if choice == 'q':
                return PieceType.QUEEN
            elif choice == 'r':
                return PieceType.ROOK
            elif choice == 'b':
                return PieceType.BISHOP
            elif choice == 'n':
                return PieceType.KNIGHT
            else:
                print("Invalid choice. Please enter q, r, b, or n.")
    
    def ask_play_again(self) -> bool:
        """Ask if user wants to play again."""
        print("\nPlay again? (y/n):")
        choice = input("> ").strip().lower()
        return choice == 'y'
    
    def show_invalid_move(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int]):
        """Display message for invalid move."""
        from_str = format_position(from_pos[0], from_pos[1])
        to_str = format_position(to_pos[0], to_pos[1])
        print(f"\nInvalid move: {from_str} -> {to_str}")
    
    def show_check(self, color: Color):
        """Display check message."""
        print(f"\n{'White' if color == Color.WHITE else 'Black'} is in check!")
    
    def show_game_over(self, result: str):
        """Display game over message."""
        if result == 'checkmate':
            winner = "Black" if self.game_state.current_turn == Color.WHITE else "White"
            print(f"\nCheckmate! {winner} wins!")
        elif result == 'stalemate':
            print("\nStalemate! The game is a draw.")
        else:
            print(f"\nGame over: {result}")
    
    def show_invalid_format(self):
        """Display invalid input format message."""
        print("\nInvalid input format. Use e.g., e2e4 or e7e8q")


def get_valid_piece_input(ui: TerminalUI) -> Optional[Tuple[int, int]]:
    """Get a valid piece selection from the user."""
    while True:
        user_input = ui.get_user_input()
        if user_input is None:
            return None
        
        if user_input in ['help', '?']:
            print("Enter move as e2e4 (from e2 to e4)")
            print("For promotion: e7e8q")
            print("Type 'quit' to exit")
            print("Type 'history' to see move history")
            print("Type 'quit' to exit")
            continue
        
        if user_input == 'history':
            ui.display_move_history()
            continue
        
        move = ui.parse_user_move(user_input)
        if move is None:
            ui.show_invalid_format()
            continue
        
        from_row, from_col, to_row, to_col, promotion = move
        
        # Validate the move exists
        piece = ui.game_state.board.get(from_row, from_col)
        if piece is None:
            print(f"No piece at {format_position(from_row, from_col)}")
            continue
        
        if piece.color != ui.game_state.current_turn:
            print(f"That is not your piece! It's {'White' if ui.game_state.current_turn == Color.WHITE else 'Black'}'s turn.")
            continue
        
        return move
