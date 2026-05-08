#!/usr/bin/env python3
"""Main game loop for terminal chess."""

import sys
from board import Board, Piece, PieceType, Color, format_position
from moves import Move, MoveValidator
from rules import GameRules, parse_move_input
from game import GameState, format_move_notation
from ui import TerminalUI, get_valid_piece_input

def main():
    """Main entry point for the chess game."""
    print("Welcome to Terminal Chess!")
    print("Enter moves in format: e2e4 (from e2 to e4)")
    print("For promotion: e7e8q (promote to queen)")
    print("Commands: 'quit' to exit, 'history' to see moves")
    print()
    
    # Initialize game state
    game_state = GameState()
    ui = TerminalUI(game_state)
    
    # Clear screen and display initial board
    ui.clear_screen()
    ui.display_board()
    
    while not game_state.is_game_over:
        # Get user input
        user_input = ui.get_user_input()
        
        if user_input is None:
            print("\nThanks for playing!")
            break
        
        # Handle special commands
        if user_input == 'quit':
            print("\nThanks for playing!")
            break
        
        if user_input == 'history':
            ui.display_move_history()
            ui.display_board()
            continue
        
        # Parse the move
        move = ui.parse_user_move(user_input)
        if move is None:
            ui.show_invalid_format()
            ui.display_board()
            continue
        
        from_row, from_col, to_row, to_col, promotion = move
        
        # Get the piece at the source position
        piece = game_state.board.get(from_row, from_col)
        if piece is None:
            print(f"No piece at {format_position(from_row, from_col)}")
            ui.display_board()
            continue
        
        if piece.color != game_state.current_turn:
            print(f"That is not your piece! It's {'White' if game_state.current_turn == Color.WHITE else 'Black'}'s turn.")
            ui.display_board()
            continue
        
        # Validate and execute the move
        if not game_state._validate_move(Move(
            from_pos=(from_row, from_col),
            to_pos=(to_row, to_col),
            piece=piece,
            promotion=promotion
        )):
            ui.show_invalid_move((from_row, from_col), (to_row, to_col))
            ui.display_board()
            continue
        
        # Check for pawn promotion
        if (piece.piece_type == PieceType.PAWN and 
            to_row in [0, 7] and promotion is None):
            promotion = ui.ask_promotion()
        
        # Execute the move
        game_move = Move(
            from_pos=(from_row, from_col),
            to_pos=(to_row, to_col),
            piece=piece,
            promotion=promotion
        )
        
        success = game_state.make_move(game_move)
        
        if success:
            ui.last_move = (from_row, from_col, to_row, to_col)
            
            # Clear screen and display updated board
            ui.clear_screen()
            ui.display_board()
            
            # If game over, show result and ask to play again
            if game_state.is_game_over:
                ui.show_game_over(game_state.result)
                if ui.ask_play_again():
                    game_state = GameState()
                    ui = TerminalUI(game_state)
                    ui.clear_screen()
                    ui.display_board()
                else:
                    print("\nThanks for playing!")
                    break
        else:
            ui.show_invalid_move((from_row, from_col), (to_row, to_col))
            ui.display_board()
    
    print("\nGoodbye!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nGame interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        sys.exit(1)
