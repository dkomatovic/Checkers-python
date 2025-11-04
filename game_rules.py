import math
import random
from copy import deepcopy
import time
class State:
    def __init__(self, board, move=None, value=None):
        self.board = board
        self.move = move
        self.value = value

    def set_value(self, value):
        self.value = value

    def get_value(self):
        return self.value

    def get_board(self):
        return self.board

    def get_parent(self):
        return self.parent

    def set_parent(self, parent):
        self.parent = parent

    def get_children(self, maximizer, mandatory_jumping):
        current_board_state = deepcopy(self.board)  # potpuna kopija matrice
        available_moves = []
        children_states = []

        if maximizer:
            available_moves = Game.find_all_computer_moves(current_board_state, mandatory_jumping)
        else:
            available_moves = (Game.find_all_player_moves(current_board_state, mandatory_jumping))

        for key, value in available_moves.items():
            old_i = key[0]
            old_j = key[1]

            for new in value:
                new_i = new[0]
                new_j = new[1]
                child_state = deepcopy(current_board_state)
                Game.make_a_move(child_state, old_i, old_j, new_i, new_j, mandatory_jumping)
                children_states.append(State(child_state, [(old_i, old_j), (new_i, new_j)]))

        return children_states


class Game:
    def __init__(self):
        self.matrix = matrix = [[0] * 8 for _ in range(8)]
        self.player_turn = True
        self.computer_pieces = 12
        self.player_pieces = 12
        self.available_moves = []
        self.mandatory_jumping = False

        for i in range(3):
            for j in range(8):
                if (i + j) % 2 == 1:
                    self.matrix[i][j] = 3

        for i in range(5, 8, 1):
            for j in range(8):
                if (i + j) % 2 == 1:
                    self.matrix[i][j] = 1

    @staticmethod
    def off_the_map(i, j):
        if i < 0 or i > 7:
            return True
        if j < 0 or j > 7:
            return True

        return False

    @staticmethod
    def form_all_possible_moves_hash(board, i, j):  # formira recnik sa svim pozicijama na mapi na koje bi figura mogla da skoci
        if board[i][j] == 0:                        # da je tabla prazna
            return False
        if Game.off_the_map(i, j):
            return False

        up_right = (i - 1, j + 1)
        up_left = (i - 1, j - 1)
        down_right = (i + 1, j + 1)
        down_left = (i + 1, j - 1)

        if Game.off_the_map(up_right[0], up_right[1]):
            up_right = (-1, -1)
        if Game.off_the_map(up_left[0], up_left[1]):
            up_left = (-1, -1)
        if Game.off_the_map(down_right[0], down_right[1]):
            down_right = (-1, -1)
        if Game.off_the_map(down_left[0], down_left[1]):
            down_left = (-1, -1)


        possible_moves = {
            "up_right": up_right,
            "up_left": up_left,
            "down_right": down_right,
            "down_left": down_left
        }

        return possible_moves

    @staticmethod
    def find_valid_moves(board, i, j):
        valid_moves = []
        possible_moves = Game.form_all_possible_moves_hash(board, i, j)
        if possible_moves == False:
            return []

        if board[i][j] == 1:
            possible_moves["down_right"] = (-1, -1)    # obicni beli ne mogu da idu dole
            possible_moves["down_left"] = (-1, -1)
        if board[i][j] == 3:
            possible_moves["up_right"] = (-1, -1)      # obicni desni ne moogu da idu gore
            possible_moves["up_left"] = (-1, -1)

        if not board[possible_moves["up_right"][0]][possible_moves["up_right"][1]] == 0:
            possible_moves["up_right"] = (-1, -1)
        if not board[possible_moves["up_left"][0]][possible_moves["up_left"][1]] == 0:
            possible_moves["up_left"] = (-1, -1)
        if not board[possible_moves["down_right"][0]][possible_moves["down_right"][1]] == 0:
            possible_moves["down_right"] = (-1, -1)
        if not board[possible_moves["down_left"][0]][possible_moves["down_left"][1]] == 0:
            possible_moves["down_left"] = (-1, -1)

        for value in possible_moves.values():
            if not value == (-1, -1):
                valid_moves.append(value)

        return valid_moves


    @staticmethod
    def form_all_possible_jumps_hash(board, i, j):
        if board[i][j] == 0:                        # da je tabla prazna
            return False
        if Game.off_the_map(i, j):
            return False

        up_right_jmp = {
            "via": (i - 1, j + 1),
            "end": (i - 2, j + 2)
        }

        up_left_jmp = {
            "via": (i - 1, j - 1),
            "end": (i - 2, j - 2)
        }

        down_right_jmp = {
            "via": (i + 1, j + 1),
            "end": (i + 2, j + 2)
        }

        down_left_jmp = {
            "via": (i + 1, j - 1),
            "end": (i + 2, j - 2)
        }

        possible_jumps = {
            "up_right_jmp": up_right_jmp,
            "up_left_jmp": up_left_jmp,
            "down_right_jmp": down_right_jmp,
            "down_left_jmp": down_left_jmp
        }

        for key, value in possible_jumps.items():
            if Game.off_the_map(value["via"][0], value["via"][1]) or Game.off_the_map(value["end"][0], value["end"][1]):
                possible_jumps[key]["via"] = (-1, -1)
                possible_jumps[key]["end"] = (-1, -1)

        return possible_jumps

    @staticmethod
    def find_valid_jumps(board, i, j):
        valid_jumps = []
        possible_jumps = Game.form_all_possible_jumps_hash(board, i, j)

        if possible_jumps == False:
            return []

        if board[i][j] == 1:
            possible_jumps["down_right_jmp"]["via"] = (-1, -1)
            possible_jumps["down_right_jmp"]["end"] = (-1, -1)  # obicni beli ne mogu da idu dole
            possible_jumps["down_left_jmp"]["via"] = (-1, -1)
            possible_jumps["down_left_jmp"]["end"] = (-1, -1)
        if board[i][j] == 3:
            possible_jumps["up_right_jmp"]["via"] = (-1, -1)
            possible_jumps["up_right_jmp"]["end"] = (-1, -1)  # obicni desni ne mogu da idu gore
            possible_jumps["up_left_jmp"]["via"] = (-1, -1)
            possible_jumps["up_left_jmp"]["end"] = (-1, -1)

        for value in possible_jumps.values():
            if value["via"] == (-1, -1) or value["end"] == (-1, -1):
                continue
            if board[i][j] in (1, 2):
                if board[value["via"][0]][value["via"][1]] in (3, 4) and board[value["end"][0]][value["end"][1]] == 0:
                    valid_jumps.append(value["end"])
            elif board[i][j] in (3, 4):
                if board[value["via"][0]][value["via"][1]] in (1, 2) and board[value["end"][0]][value["end"][1]] == 0:
                    valid_jumps.append(value["end"])

        return valid_jumps

    @staticmethod
    def valid_moves_for_selection(board, i, j, mandatory_jumping):
        valid_moves = Game.find_valid_moves(board, i, j)
        valid_jumps = Game.find_valid_jumps(board, i, j)

        if mandatory_jumping:
            if len(valid_jumps) > 0:
                return valid_jumps
            else:
                return valid_moves
        else:
            return valid_moves + valid_jumps

    @staticmethod
    def move(board, old_i, old_j, new_i, new_j):
        if board[old_i][old_j] == 1 and new_i == 0:
            figure = 2
        elif board[old_i][old_j] == 3 and new_i == 7:
            figure = 4
        else:
            figure = board[old_i][old_j]

        board[old_i][old_j] = 0
        board[new_i][new_j] = figure  # prepravi da ako je new_i i new_j prvi ili poslednji red da figura bude dama

    @staticmethod
    def jump(board, old_i, old_j, new_i, new_j):
        if board[old_i][old_j] == 1 and new_i == 0:
            figure = 2
        elif board[old_i][old_j] == 3 and new_i == 7:
            figure = 4
        else:
            figure = board[old_i][old_j]

        if new_i - old_i > 0:
            m = 1
        else:
            m = -1
        if new_j - old_j > 0:
            n = 1
        else:
            n = -1

        middle_i = old_i + m
        middle_j = old_j + n

        board[old_i][old_j] = 0
        board[middle_i][middle_j] = 0
        board[new_i][new_j] = figure      # postajanje dama

    @staticmethod
    def make_a_move(board, old_i, old_j, new_i, new_j, mandatory_jumping):
        valid_moves = Game.find_valid_moves(board, old_i, old_j)
        valid_jumps = Game.find_valid_jumps(board, old_i, old_j)

        if mandatory_jumping:
            if len(valid_jumps) > 0:
                if (new_i, new_j) not in valid_jumps:
                    return
                else:
                    Game.jump(board, old_i, old_j, new_i, new_j)
            elif len(valid_jumps) == 0:
                if (new_i, new_j) not in valid_moves:
                    return
                else:
                    Game.move(board, old_i, old_j, new_i, new_j)
        else:
            if (new_i, new_j) in valid_moves:
                Game.move(board, old_i, old_j, new_i, new_j)
            elif (new_i, new_j) in valid_jumps:
                Game.jump(board, old_i, old_j, new_i, new_j)

    # VRV CELU BRISEM
    @staticmethod
    def calculate_heuristics(board):
        result = 0
        computers = 0
        humans = 0
        for i in range(8):
            for j in range(8):
                if board[i][j] == 3 or board[i][j] == 4:
                    computers += 1

                    if board[i][j] == 3:
                        result += 5
                    if board[i][j] == 4:
                        result += 10
                    if i == 0 or j == 0 or i == 7 or j == 7:
                        result += 7
                    if Game.off_the_map(i, j) or Game.off_the_map(i + 1, j + 1):
                        continue
                    if (board[i + 1][j - 1] == 1 or board[i + 1][j - 1] == 2) and board[i - 1][j + 1] == 0:
                        result -= 4
                    if (board[i + 1][j + 1] == 1 or board[i + 1][j + 1] == 2) and board[i - 1][j - 1] == 0:
                        result -= 4
                    if board[i - 1][j - 1] == 2 and board[i + 1][j + 1] == 0:
                        result -= 4

                    if board[i - 1][j + 1] == 2 and board[i + 1][j - 1] == 0:
                        result -= 4
                    if i + 2 > 7 or i - 2 < 0:
                        continue
                    if (board[i + 1][j - 1] == 2 or board[i + 1][j - 1] == 1) and board[i + 2][j - 2] == 0:
                        result += 7
                    if i + 2 > 7 or j + 2 > 7:
                        continue
                    if (board[i + 1][j + 1] == 2 or board[i + 1][j + 1] == 1) and board[i + 2][j + 2] == 0:
                        result += 7

                elif board[i][j] == 1 or board[i][j] == 2:
                    humans += 2

        return result + computers - humans

    # funkcija vraca hashmapu mogucih poteza za figure koje imaju poteze
    @staticmethod
    def find_all_player_moves(board, mandatory_jumping):
        all_player_moves = {}
        for i in range(8):
            for j in range(8):
                if board[i][j] == 1 or board[i][j] == 2:
                    one_player_moves = Game.valid_moves_for_selection(board, i, j, mandatory_jumping)

                    if len(one_player_moves) > 0:
                        all_player_moves[(i, j)] = one_player_moves

        return all_player_moves

    @staticmethod
    def find_all_computer_moves(board, mandatory_jumping):
        all_computer_moves = {}
        for i in range(8):
            for j in range(8):
                if board[i][j] == 3 or board[i][j] == 4:
                    one_computer_moves = Game.valid_moves_for_selection(board, i, j, mandatory_jumping)

                    if len(one_computer_moves) > 0:
                        all_computer_moves[(i, j)] = one_computer_moves

        return all_computer_moves

    @staticmethod
    def game_over(board, mandatory_jumping):
        computer_pieces = 0
        player_pieces = 0
        for i in range(8):
            for j in range(8):
                if board[i][j] in (1, 2):
                    player_pieces += 1
                elif board[i][j] in (3, 4):
                    computer_pieces += 1

        player_moves = Game.find_all_player_moves(board, mandatory_jumping)
        computer_moves = Game.find_all_computer_moves(board, mandatory_jumping)

        if computer_pieces == 0 and player_pieces != 0:
            return -1
        if computer_pieces != 0 and player_pieces == 0:
            return 1
        if len(player_moves.keys()) != 0 and len(computer_moves.keys()) == 0:
            return -1
        if len(player_moves.keys()) == 0 and len(computer_moves.keys()) != 0:
            return 1

        return 0

    @staticmethod
    def minimax(board, depth, a, b, maximizer, mandatory_jumping):
        if depth == 0 or Game.game_over(board, mandatory_jumping) in (-1, 1):
            return Game.calculate_heuristics(board)

        current_state = State(deepcopy(board))

        if maximizer:
            max_eval = -math.inf
            child_states = current_state.get_children(True, mandatory_jumping)
            for child_state in child_states:
                value = Game.minimax(child_state.get_board(), depth-1, a, b, False, mandatory_jumping)
                max_eval = max(max_eval, value)
                a = max(a, value)
                if a >= b:
                    break
            current_state.set_value(max_eval)
            return max_eval

        else:
            min_eval = math.inf
            child_states = current_state.get_children(False, mandatory_jumping)
            for child_state in child_states:
                value = Game.minimax(child_state.get_board(), depth - 1, a, b, True, mandatory_jumping)
                min_eval = min(min_eval, value)
                b = min(b, value)
                if b <= a:
                    break
            current_state.set_value(min_eval)
            return min_eval

    # mozda static

    def computer_make_a_move(self):
        current_state = State(deepcopy(self.matrix))

        first_computer_moves = current_state.get_children(True, self.mandatory_jumping)

        children = {}
        for i in range(len(first_computer_moves)):
            child = first_computer_moves[i]
            value = Game.minimax(child.get_board(), 4, -math.inf, math.inf, False, self.mandatory_jumping)
            children[value] = child

        new_board = children[max(children)].get_board()
        self.matrix = new_board
        self.player_turn = True

    def best_move_for_player(self):
        current_state = State(deepcopy(self.matrix))

        first_player_moves = current_state.get_children(False, self.mandatory_jumping)
        children = {}
        for i in range(len(first_player_moves)):
            child = first_player_moves[i]
            value = Game.minimax(child.get_board(), 4, -math.inf, math.inf, True, self.mandatory_jumping)
            children[value] = child

        best_move = children[min(children)].move
        return best_move

if __name__ == "__main__":
    board = Game()

    board.best_move_for_player()



