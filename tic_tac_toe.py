import pygame
import sys
from enum import Enum
from button import Button
import random


# Initialize Pygame 
pygame.init()

# --------------------------------------------- SCREEN SETUP ----------------------------------------------------- #
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode(
    (WIDTH, HEIGHT),
    pygame.SCALED | pygame.DOUBLEBUF,
    vsync=1
)

pygame.display.set_caption("Tic Tac Toe")
clock = pygame.time.Clock()

# --------------------------------------------- GRID VARIABLES ----------------------------------------------------- #
CELL_SIZE = 150
ROWS = COLS = 3
GRID_WIDTH = COLS * CELL_SIZE
GRID_HEIGHT = ROWS * CELL_SIZE
OFFSET_X = (WIDTH - GRID_WIDTH) // 2
OFFSET_Y = (HEIGHT - GRID_HEIGHT) // 2

# Board state: None = empty, 'X' or 'O'
board = [[None for _ in range(COLS)] for _ in range(ROWS)]

# --------------------------------------------- PLAYERS ----------------------------------------------------- #
player_1 = 'X'
player_2 = 'O'
current_player = player_1

# --------------------------------------------- GAME VARIABLES ----------------------------------------------------- #
game_over = False
winner = None

# --------------------------------------------- DRAW GRID ----------------------------------------------------- #
def draw_grid():
    for row in range(ROWS):
        for col in range(COLS):
            rect = pygame.Rect(
                OFFSET_X + col * CELL_SIZE,
                OFFSET_Y + row * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE
            )
            pygame.draw.rect(screen, (30, 30, 30), rect, 1)

# --------------------------------------------- DRAW SYMBOL ----------------------------------------------------- #
def draw_symbol(row, col, symbol):
    center_x = OFFSET_X + col * CELL_SIZE + CELL_SIZE // 2
    center_y = OFFSET_Y + row * CELL_SIZE + CELL_SIZE // 2
    padding = 20  # space from edges
    if symbol == 'X':
        pygame.draw.line(screen, (255, 0, 0),
                         (center_x - CELL_SIZE//2 + padding, center_y - CELL_SIZE//2 + padding),
                         (center_x + CELL_SIZE//2 - padding, center_y + CELL_SIZE//2 - padding), 3)
        pygame.draw.line(screen, (255, 0, 0),
                         (center_x + CELL_SIZE//2 - padding, center_y - CELL_SIZE//2 + padding),
                         (center_x - CELL_SIZE//2 + padding, center_y + CELL_SIZE//2 - padding), 3)
    elif symbol == 'O':
        pygame.draw.circle(screen, (0, 0, 255),
                           (center_x, center_y), CELL_SIZE//2 - padding, 3)

# --------------------------------------------- DRAW ALL SYMBOLS ----------------------------------------------------- #
def draw_symbols():
    for row in range(ROWS):
        for col in range(COLS):
            if board[row][col] is not None:
                draw_symbol(row, col, board[row][col])
# --------------------------------------------- DISPLAY CURRENT PLAYER ----------------------------------------------------- #
def display_current_player():
    text = f"Current Player: {current_player}"
    font = pygame.font.SysFont('arial', 20)
    text_surface = font.render(text, True, (0, 0, 0))
    screen.blit(text_surface, (20, 20))

# --------------------------------------------- GET CELL FROM MOUSE ----------------------------------------------------- #
def get_cell_from_mouse(pos):
    mouse_x, mouse_y = pos
    col = (mouse_x - OFFSET_X) // CELL_SIZE
    row = (mouse_y - OFFSET_Y) // CELL_SIZE
    if 0 <= col < COLS and 0 <= row < ROWS:
        return row, col
    return None

# --------------------------------------------- CHECK WINNER ----------------------------------------------------- #
def check_winner(board = board):
    for player in [player_1, player_2]:
        # Rows
        for row in range(ROWS):
            if all(board[row][col] == player for col in range(COLS)):
                return player
        # Columns
        for col in range(COLS):
            if all(board[row][col] == player for row in range(ROWS)):
                return player
        # Diagonals
        if all(board[i][i] == player for i in range(ROWS)):
            return player
        if all(board[i][ROWS - 1 - i] == player for i in range(ROWS)):
            return player
        
        #  No winner condition
        if all(board[row][col] is not None for row in range(ROWS) for col in range(COLS)):
            return 'Draw'
    return None

# -------------------------------------------- AI MOVE ----------------------------------------------------- #
class Difficulty(Enum):
    EASY = 1
    MEDIUM = 2
    HARD = 3

set_difficulty = Difficulty.EASY

def ai_make_move():
    global set_difficulty
    
    empty_cells = [(row, col)  for row in range(ROWS) for col in range(COLS) if board[row][col] == None]

    if not empty_cells:
        return

    if set_difficulty == Difficulty.EASY:
        row, col = random.choice(empty_cells)
        board[row][col] = AI_PLAYER
        
    elif set_difficulty == Difficulty.MEDIUM:
        depth = 2
        row, col = best_move(board, depth)
        if row is not None and col is not None:
            board[row][col] = AI_PLAYER

    elif set_difficulty == Difficulty.HARD:
        depth = 4
        row, col = best_move(board, depth)
        if row is not None and col is not None:
            board[row][col] = AI_PLAYER

# -------------------------------------------- EVALUATE BOARD ----------------------------------------------------- #
def evaluate_board(board):
    winner = check_winner(board)
    if winner == AI_PLAYER:
        return float('inf')
    elif winner == HUMAN_PLAYER:
        return -float('inf')
    elif winner == 'Draw':
        return 0
    score = 0
    # Evaluate rows, columns, and diagonals
    def score_window(window):
        nonlocal score
        if window.count(AI_PLAYER) == 2 and window.count(None) == 1:
            score += 1000
        if window.count(HUMAN_PLAYER) == 2 and window.count(None) == 1:
            score -= 800

    for row in range(ROWS):
        score_window([board[row][col] for col in range(COLS)])
    for col in range(COLS):
        score_window([board[row][col] for row in range(ROWS)])
    
    score_window([board[i][i] for i in range(ROWS)])
    score_window([board[i][ROWS - 1 - i] for i in range(ROWS)])
    return score
        
# -------------------------------------------- MINI-MAX ALGORITHM ----------------------------------------------------- #
def mini_max(board, depth, alpha = -float("inf"), beta = float("inf"), is_maximazing_player = True):
    if check_winner(board) != None or depth == 0:
        return evaluate_board(board)
    
    if is_maximazing_player:
        best_score = -float('inf')
        for row in range(ROWS):
            for col in range(COLS):
                if board[row][col] is None:
                    board[row][col] = AI_PLAYER
                    score = mini_max(board, depth - 1, alpha, beta,False)
                    board[row][col] = None

                    best_score = max(score, best_score)
                    alpha = max(alpha, score)

                    if beta <= alpha:
                        break

        return best_score
    else:
        best_score = float('inf')
        for row in range(ROWS):
            for col in range(COLS):
                if board[row][col] is None:
                    board[row][col] = HUMAN_PLAYER
                    score = mini_max(board, depth - 1, True)
                    board[row][col] = None

                    best_score = min(score, best_score)
                    beta = min(beta, score)
                    
                    if beta <= alpha:
                        break
        return best_score

def best_move(board, depth):
    best_score = -float('inf')
    move = None

    for row in range(ROWS):
        for col in range(COLS):
            if board[row][col] is None:
                board[row][col] = AI_PLAYER
                score = mini_max(board, depth, is_maximazing_player=False)
                board[row][col] = None

                if score > best_score:
                    best_score = score
                    move = (row, col)

    return move





# ------------------------------------------------------ GAME STATES ----------------------------------------------------- #
class GameState(Enum):
    MENU_STATE = 1
    GAME_STATE = 2
    CHOOSE_SYMBOL = 3
    DIFFICULTY_SELECTION = 4


# ------------------------------------------------------ GAME MODES ----------------------------------------------------- #

class GameMode(Enum):
    PLAYER_VS_PLAYER = 1
    PLAYER_VS_COMPUTER = 2

game_state = GameState.MENU_STATE
game_mode = GameMode.PLAYER_VS_PLAYER
AI_PLAYER = player_2  # AI plays as 'O'
HUMAN_PLAYER = player_1 # Human plays as 'X'

# ----------------------------------------------------- BUTTON ACTIONS ----------------------------------------------------- #
def start_pvp():
    global game_state, game_mode
    game_mode = GameMode.PLAYER_VS_PLAYER
    game_state = GameState.GAME_STATE

def start_pve():
    global game_state, game_mode
    game_mode = GameMode.PLAYER_VS_COMPUTER
    game_state = GameState.CHOOSE_SYMBOL


def choose_X():
    global HUMAN_PLAYER, AI_PLAYER, game_state, current_player
    HUMAN_PLAYER = 'X'
    AI_PLAYER = 'O'
    current_player = HUMAN_PLAYER
    game_state = GameState.DIFFICULTY_SELECTION

def choose_O():
    global HUMAN_PLAYER, AI_PLAYER, game_state, current_player
    HUMAN_PLAYER = 'O'
    AI_PLAYER = 'X'
    current_player = AI_PLAYER
    game_state = GameState.DIFFICULTY_SELECTION


def choose_difficulty_easy():
    global game_state, set_difficulty
    set_difficulty = Difficulty.EASY
    game_state = GameState.GAME_STATE

def choose_difficulty_medium():
    global set_difficulty, game_state
    global game_state
    set_difficulty = Difficulty.MEDIUM
    game_state = GameState.GAME_STATE

def choose_difficulty_hard():
    global set_difficulty, game_state
    global game_state
    set_difficulty = Difficulty.HARD
    game_state = GameState.GAME_STATE

# ----------------------------------------------------- BUTTONS ----------------------------------------------------- #
button_pvp = Button(
    WIDTH // 2 - 150, HEIGHT // 2 - 20,
    300, 60,
    "Player vs Player",
    start_pvp
)

button_pve = Button(
    WIDTH // 2 - 150, HEIGHT // 2 + 60,
    300, 60,
    "Player vs AI",
    start_pve
)
button_symbol = Button(
    WIDTH // 2 - 150, HEIGHT // 2 + 140,
    300, 60,
    "Choose Symbol X",
    choose_X
)
button_symbol_O = Button(
    WIDTH // 2 - 150, HEIGHT // 2 + 220,
    300, 60,
    "Choose Symbol O",
    choose_O
)

button_difficulty_easy = Button(
    WIDTH // 2 - 150, HEIGHT // 2 + 60,
    300, 60,
    "Easy",
    choose_difficulty_easy
)
button_difficulty_medium = Button(
    WIDTH // 2 - 150, HEIGHT // 2 + 140,
    300, 60,
    "Medium",
    choose_difficulty_medium
)
button_difficulty_hard = Button(
    WIDTH // 2 - 150, HEIGHT // 2 + 220,
    300, 60,
    "Hard",
    choose_difficulty_hard
)


# Main game loop
def main():
    global current_player, game_over, winner, game_state

    while True:

        if game_state == GameState.GAME_STATE:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                # Mouse click handling in PLAYER VS PLAYER mode
                if event.type == pygame.MOUSEBUTTONDOWN and not game_over and game_mode == GameMode.PLAYER_VS_PLAYER:
                    cell = get_cell_from_mouse(event.pos)
                    if cell:
                        row, col = cell
                        if board[row][col] is None:
                            board[row][col] = current_player
                            # Switch player
                            current_player = player_2 if current_player == player_1 else player_1
                # Mouse click handling in PLAYER VS COMPUTER mode
        
                if event.type == pygame.MOUSEBUTTONDOWN and not game_over and game_mode == GameMode.PLAYER_VS_COMPUTER:
                    if current_player == HUMAN_PLAYER:
                        cell = get_cell_from_mouse(event.pos)
                        if cell:
                            row, col = cell
                            if board[row][col] is None:
                                board[row][col] = current_player
                                # Switch to AI player
                                current_player = AI_PLAYER
            
                # Reset game
                if event.type == pygame.KEYDOWN and game_over:
                    if event.key == pygame.K_r:
                        board[:] = [[None for _ in range(COLS)] for _ in range(ROWS)]
                        current_player = HUMAN_PLAYER if HUMAN_PLAYER == 'X' else AI_PLAYER
                        game_over = False
                        winner = None
                    if event.key == pygame.K_m:
                        board[:] = [[None for _ in range(COLS)] for _ in range(ROWS)]
                        current_player = current_player = HUMAN_PLAYER if HUMAN_PLAYER == 'X' else AI_PLAYER
                        game_over = False
                        winner = None
                        game_state = GameState.MENU_STATE
            if not game_over and game_mode == GameMode.PLAYER_VS_COMPUTER and current_player == AI_PLAYER:
                    if check_winner() == None:
                        ai_make_move()
                    # Switch back to human player
                    current_player = HUMAN_PLAYER
            # Drawing The Screen
            screen.fill((255, 255, 255))
            draw_grid()
            draw_symbols()
            display_current_player()
            # Check winner
            if not game_over:
                winner = check_winner()
                if winner:
                    game_over = True

            # Display winner
            if winner != None and winner != 'Draw':
                text_surface = pygame.font.SysFont('arial', 35).render(f"Player {winner} wins!", True, (0, 128, 0))
                screen.blit(text_surface, (WIDTH//2 - text_surface.get_width()//2, 20))
            elif winner == 'Draw':
                text_surface = pygame.font.SysFont('arial', 35).render("It's a Draw!", True, (128, 0, 0))
                screen.blit(text_surface, (WIDTH//2 - text_surface.get_width()//2, 20))
            # Display instructions
            if game_over:
                instr_surface = pygame.font.SysFont('arial', 20).render("Press R to restart", True, (0, 0, 0))
                go_menu_text = pygame.font.SysFont('arial', 20).render("Press M to return to Menu", True, (0, 0, 0))
                screen.blit(go_menu_text, (WIDTH//2 - go_menu_text.get_width()//2, HEIGHT - 70))
                screen.blit(instr_surface, (WIDTH//2 - instr_surface.get_width()//2, HEIGHT - 40))

            pygame.display.flip()
        elif game_state == GameState.MENU_STATE:
            screen.fill((225, 225, 225))
            title_font = pygame.font.SysFont('arial', 60)
            title_surface = title_font.render("Tic Tac Toe", True, (0, 0, 0))
            screen.blit(title_surface, (WIDTH//2 - title_surface.get_width()//2, HEIGHT//2 - 100))
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                button_pvp.handle_event(event)
                button_pve.handle_event(event)
            
            button_pvp.draw(screen)
            button_pve.draw(screen)
            
            pygame.display.flip()
        elif game_state == GameState.CHOOSE_SYMBOL:
            screen.fill((180, 180, 250))
            title_font = pygame.font.SysFont('arial', 50)
            title_surface = title_font.render("Choose Your Symbol", True, (0, 0, 0))
            screen.blit(title_surface, (WIDTH//2 - title_surface.get_width()//2, HEIGHT//2 - 100))
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                button_symbol.handle_event(event)
                button_symbol_O.handle_event(event)
            
            button_symbol.draw(screen)
            button_symbol_O.draw(screen)
            pygame.display.flip()
        
        elif game_state == GameState.DIFFICULTY_SELECTION:
            screen.fill((245, 245, 245))
            title_font = pygame.font.SysFont('arial', 50)
            title_surface = title_font.render("Select Difficulty", True, (0, 0, 0))
            screen.blit(title_surface, (WIDTH//2 - title_surface.get_width()//2, HEIGHT//2 - 100))
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                button_difficulty_easy.handle_event(event)
                button_difficulty_medium.handle_event(event)
                button_difficulty_hard.handle_event(event)

            button_difficulty_easy.draw(screen)
            button_difficulty_medium.draw(screen)
            button_difficulty_hard.draw(screen)
            pygame.display.flip()
            
            
              
            
        clock.tick(60)  
main()

