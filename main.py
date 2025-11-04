from game_rules import Game

import pygame  
import sys

width, height = 688, 688
rows, cols = 8, 8
square_size = width // cols
padding = 7

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BEIGE = (255, 249, 220)
LIGHT_BLUE = (229, 255, 255)
MEDIUM_BLUE = (40, 180, 208)
DARK_BLUE = (0, 84, 101)
GOLD = (255, 196, 0)
GREEN = (175, 246, 157)

START_SCREEN = "start_screen"   # ovde se mozda nesto kosi
GAME_SCREEN = "game_screen"
END_SCREEN = "end_screen"

pygame.init()
window = pygame.display.set_mode((width, height))
pygame.display.set_caption("Dame")

MANDATORY_JMP = False
WINNER = 0


def draw_text(surface, text, font, size, color, pos):
    font = pygame.font.Font(font, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.center = pos
    surface.blit(text_surface, text_rect)


def draw_empty_board():
    window.fill(MEDIUM_BLUE)

    for row in range(rows):
        for col in range(row % 2, rows, 2):
            pygame.draw.rect(window, LIGHT_BLUE, (row * square_size, col * square_size, square_size, square_size))


def calculate_center_piece_position(i, j, square_size):
    x = square_size * j + square_size // 2
    y = square_size * i + square_size // 2

    return x, y


def calculate_position_from_coordinates(x, y):
    j = x // square_size
    i = y // square_size

    return i, j


def draw_piece(color, i, j, gold):
    x, y = calculate_center_piece_position(i, j, square_size)
    radius = square_size // 2 - padding

    if gold:
        pygame.draw.circle(window, GOLD, (x, y), radius)
        pygame.draw.circle(window, color, (x, y), radius - 4)
    else:
        pygame.draw.circle(window, color, (x, y), radius)


def draw_valid_move(i, j, color):
    x, y = calculate_center_piece_position(i, j, square_size)
    radius = 15
    pygame.draw.circle(window, color, (x, y), radius)


def draw_valid_moves(valid_moves):
    for move in valid_moves:
        draw_valid_move(move[0], move[1], GREEN)


def highlight_selected_piece(board, i, j, mandatory_jumping):
    draw_piece(GREEN, i, j, False)
    valid_moves = Game.valid_moves_for_selection(board, i, j, mandatory_jumping)

    if not valid_moves == []:
        draw_valid_moves(valid_moves)

    return valid_moves


def highlight_best_move(best_move):
    draw_piece(GOLD, best_move[0][0], best_move[0][1], False)
    draw_valid_move(best_move[1][0], best_move[1][1], GOLD)


def draw_pieces(matrix):
    for i in range(rows):
        for j in range(cols):
            if matrix[i][j] == 0:
                continue
            elif matrix[i][j] == 1:     # obicna bela figura
                draw_piece(WHITE, i, j, False)
            elif matrix[i][j] == 2:     # bela dama
                draw_piece(WHITE, i, j, True)
            elif matrix[i][j] == 3:     # obicna crna figura
                draw_piece(DARK_BLUE, i, j, False)
            elif matrix[i][j] == 4:     # crna dama
                draw_piece(DARK_BLUE, i, j, True)


# font za dugmice
font = pygame.font.SysFont("arial", 36)


def draw_button(button, hover=False):
    color = MEDIUM_BLUE if hover else DARK_BLUE
    pygame.draw.rect(window, color, button["rectangle"])

    text_surface = font.render(button["text"], True, WHITE)
    text_rect = text_surface.get_rect(center=button["rectangle"].center)
    window.blit(text_surface, text_rect)


def start_screen():
    global MANDATORY_JMP
    mandatory_btn = {"rectangle": pygame.Rect(194, 300, 300, 70), "text": "Mandatory"}
    not_mandatory_btn = {"rectangle": pygame.Rect(194, 400, 300, 70), "text": "Not mandatory"}

    title_font_size = 100
    title_font = pygame.font.SysFont("arial", title_font_size, bold=True)

    label_font_size = 36
    label_font = pygame.font.SysFont("arial", label_font_size)

    label2_font_size = 25
    label2_font = pygame.font.SysFont("arial", label2_font_size)

    title_text = "CHECKERS"
    title_text_color = DARK_BLUE
    title_text_surface = title_font.render(title_text, True, title_text_color)
    title_text_rect = title_text_surface.get_rect()
    title_text_rect.center = (width // 2, 100)

    label_text = "Pick a game mode. Jumping is:"
    label_text_surface = label_font.render(label_text, True, title_text_color)
    label_text_rect = label_text_surface.get_rect()
    label_text_rect.center = (width // 2, 250)

    label2_text = "For a hint press CTRL + H"
    label2_text_surface = label2_font.render(label2_text, True, title_text_color)
    label2_text_rect = label2_text_surface.get_rect()
    label2_text_rect.center = (width // 2, 600)

    label3_text = "If you want to quit during the game press ESC"
    label3_text_surface = label2_font.render(label3_text, True, title_text_color)
    label3_text_rect = label3_text_surface.get_rect()
    label3_text_rect.center = (width // 2, 640)

    run = True
    while run:
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if mandatory_btn["rectangle"].collidepoint(event.pos):
                    print("Mandatory")
                    MANDATORY_JMP = True
                    return GAME_SCREEN
                if not_mandatory_btn["rectangle"].collidepoint(event.pos):
                    print("Not mandatory")
                    MANDATORY_JMP = False
                    return GAME_SCREEN

        window.fill(LIGHT_BLUE)
        hover1 = mandatory_btn["rectangle"].collidepoint(mouse_pos)
        draw_button(mandatory_btn, hover1)
        hover2 = not_mandatory_btn["rectangle"].collidepoint(mouse_pos)
        draw_button(not_mandatory_btn, hover2)
        window.blit(title_text_surface, title_text_rect)
        window.blit(label_text_surface, label_text_rect)
        window.blit(label2_text_surface, label2_text_rect)
        window.blit(label3_text_surface, label3_text_rect)


        pygame.display.flip()


def game_screen():
    global WINNER
    game = Game()
    game.mandatory_jumping = MANDATORY_JMP
    running = True
    selected = False
    best_player_move = []
    valid_moves = []

    while running:

        draw_empty_board()
        #matrica
        draw_pieces(game.matrix)
        if selected != False:
            #matrica
            # ako je korisnikov red da igra i ako je kliknuo na svoju figuru treba da oznaci tu figuru i njene validne poteze
            valid_moves = highlight_selected_piece(game.matrix, selected[0], selected[1], game.mandatory_jumping)
        if not best_player_move == []:
            highlight_best_move(best_player_move)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            game_end = Game.game_over(game.matrix, game.mandatory_jumping)
            if game_end == -1:
                print("Player won")
                WINNER = "Player"
                return END_SCREEN
            elif game_end == 1:
                print("Computer won")
                WINNER = "Computer"
                return END_SCREEN

            if not game.player_turn:
                game.computer_make_a_move()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return END_SCREEN
                mods = pygame.key.get_mods()
                if mods & pygame.KMOD_CTRL and event.key == pygame.K_h:
                    best_player_move = game.best_move_for_player()
                    selected = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                # dobijamo poziciju polja table na koju je korisnik kliknuo
                mouse_position = pygame.mouse.get_pos()
                clicked = calculate_position_from_coordinates(mouse_position[0], mouse_position[1])
                print(f"Clicked: {clicked}")

                best_player_move = []

                #matrica
                if game.matrix[clicked[0]][clicked[1]] in (1,2) and game.player_turn:
                    selected = clicked
                    print(f"Selected: {selected}")
                elif (clicked[0], clicked[1]) in valid_moves:
                    game.make_a_move(game.matrix, selected[0], selected[1], clicked[0], clicked[1], game.mandatory_jumping)
                    game.player_turn = False

                    selected = False
                    valid_moves = []
                else:
                    selected = False
                    valid_moves = []

        pygame.display.flip()

    pygame.quit()
    sys.exit()


def end_screen():
    restart_btn = {"rectangle": pygame.Rect(194, 300, 300, 70), "text": "Restart"}
    exit_btn = {"rectangle": pygame.Rect(194, 400, 300, 70), "text": "Exit game"}

    label_text = f"Game over. {WINNER} won"
    label_text_surface = font.render(label_text, True, DARK_BLUE)
    label_text_rect = label_text_surface.get_rect()
    label_text_rect.center = (width // 2, 250)

    while True:
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_btn["rectangle"].collidepoint(event.pos):
                    return START_SCREEN
                elif exit_btn["rectangle"].collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

        window.fill(LIGHT_BLUE)
        hover1 = restart_btn["rectangle"].collidepoint(mouse_pos)
        draw_button(restart_btn, hover1)
        hover2 = exit_btn["rectangle"].collidepoint(mouse_pos)
        draw_button(exit_btn, hover2)
        window.blit(label_text_surface, label_text_rect)

        pygame.display.flip()


def main():
    current_screen = START_SCREEN
    global WINNER
    WINNER = "Nobody"

    while True:
        if current_screen == START_SCREEN:
            current_screen = start_screen()
        elif current_screen == GAME_SCREEN:
            current_screen = game_screen()
        elif current_screen == END_SCREEN:
            current_screen = end_screen()


if __name__ == "__main__":
    main()
