import pygame
import math
import sys

# --- CONFIGURATION INITIALE (Équivalent de main.js) ---
pygame.init()
WIDTH, HEIGHT = 900, 500
FPS = 60
ROWS, COLS = 5, 9

# Couleurs
GREEN = (0, 128, 0)
RED = (200, 0, 0)
BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BG_COLOR = (240, 230, 200)

# Calcul des positions sur le canvas
def get_xy(i, j):
    x = 50 + j * 100
    y = 50 + i * 100
    return x, y

def distance(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)

# Vérifie si une position a des diagonales (Équivalent de pariter() dans lines.js)
def has_diagonals(i, j):
    return (i + j) % 2 == 0

# --- CLASSES ---

class Piece:
    # Équivalent de pieces.js
    def __init__(self, player, i, j, color):
        self.player = player
        self.i = i
        self.j = j
        self.x, self.y = get_xy(i, j)
        self.color = color
        self.color_origine = color
        self.radius = 15
        self.selected = False

    def select(self):
        self.selected = True
        self.color = BLUE

    def deselect(self):
        self.selected = False
        self.color = self.color_origine

    def move_to(self, i, j):
        self.i = i
        self.j = j
        self.x, self.y = get_xy(i, j)
        
    def draw(self, surface):
        border_color = (149, 51, 156) if self.selected else (0, 51, 0)
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, border_color, (int(self.x), int(self.y)), self.radius, 3)


class Game:
    # Regroupe gestion_tour.js, controle_prise.js, prise_cont.js, prise_abso.js
    def __init__(self):
        self.pieces = []
        self.current_player = "player1"
        self.current_color = RED
        self.selected_piece = None
        self.init_board()
        
        # États de jeu
        self.state = "PLAYING" # "PLAYING", "CHOOSING_CAPTURE", "GAME_OVER"
        self.pending_contact = []
        self.pending_abso = []

    def init_board(self):
        # Initialisation Joueur 2 (Vert)
        for i in range(2):
            for j in range(COLS):
                self.pieces.append(Piece("player2", i, j, GREEN))
        for j in [0, 2, 6, 8]:
            self.pieces.append(Piece("player2", 2, j, GREEN))
            
        # Initialisation Joueur 1 (Rouge)
        for j in [1, 3, 5, 7]:
            self.pieces.append(Piece("player1", 2, j, RED))
        for i in range(3, ROWS):
            for j in range(COLS):
                self.pieces.append(Piece("player1", i, j, RED))

    def get_piece_at(self, i, j):
        for piece in self.pieces:
            if piece.i == i and piece.j == j:
                return piece
        return None

    def draw_board(self, surface):
        surface.fill(BG_COLOR)
        # Dessiner les lignes (Équivalent de lines.js)
        for i in range(ROWS):
            for j in range(COLS):
                x1, y1 = get_xy(i, j)
                # Ligne horizontale
                if j < COLS - 1:
                    x2, y2 = get_xy(i, j + 1)
                    pygame.draw.line(surface, BLACK, (x1, y1), (x2, y2), 2)
                # Ligne verticale
                if i < ROWS - 1:
                    x2, y2 = get_xy(i + 1, j)
                    pygame.draw.line(surface, BLACK, (x1, y1), (x2, y2), 2)
                # Diagonales
                if has_diagonals(i, j):
                    if i < ROWS - 1 and j < COLS - 1: # Bas-Droite
                        x2, y2 = get_xy(i + 1, j + 1)
                        pygame.draw.line(surface, BLACK, (x1, y1), (x2, y2), 2)
                    if i < ROWS - 1 and j > 0: # Bas-Gauche
                        x2, y2 = get_xy(i + 1, j - 1)
                        pygame.draw.line(surface, BLACK, (x1, y1), (x2, y2), 2)

        # Dessiner les pièces
        for piece in self.pieces:
            piece.draw(surface)
            
        # Afficher texte si choix nécessaire
        if self.state == "CHOOSING_CAPTURE":
            font = pygame.font.SysFont(None, 36)
            text = font.render("Double prise ! Appuyez sur 'C' (Contact) ou 'A' (Absorption)", True, BLACK)
            surface.blit(text, (WIDTH//2 - text.get_width()//2, 10))
        elif self.state == "GAME_OVER":
            font = pygame.font.SysFont(None, 48)
            winner = "Rouge" if self.current_color == GREEN else "Vert"
            text = font.render(f"Fin du jeu ! Victoire : {winner}", True, BLACK)
            surface.blit(text, (WIDTH//2 - text.get_width()//2, 10))

    def handle_click(self, mouse_x, mouse_y):
        if self.state != "PLAYING": return

        # 1. Sélectionner une pièce (Équivalent de deplacement.js - selectionerUnepiece)
        clicked_piece = None
        for piece in self.pieces:
            if distance(mouse_x, mouse_y, piece.x, piece.y) < 20:
                clicked_piece = piece
                break

        if clicked_piece:
            if clicked_piece.color_origine == self.current_color:
                if self.selected_piece:
                    self.selected_piece.deselect()
                self.selected_piece = clicked_piece
                self.selected_piece.select()
            return

        # 2. Déplacer la pièce (Équivalent de position_pour_deplacer)
        if self.selected_piece:
            # Trouver l'intersection la plus proche
            best_dist = float('inf')
            best_i, best_j = -1, -1
            
            for i in range(ROWS):
                for j in range(COLS):
                    x, y = get_xy(i, j)
                    dist = distance(mouse_x, mouse_y, x, y)
                    if dist < 30 and dist < best_dist:
                        best_dist = dist
                        best_i, best_j = i, j
            
            if best_i != -1:
                self.try_move(best_i, best_j)

    def try_move(self, dest_i, dest_j):
        src_i, src_j = self.selected_piece.i, self.selected_piece.j
        di = dest_i - src_i
        dj = dest_j - src_j

        # Vérifier si le mouvement est valide (1 case de distance, suit les lignes)
        if abs(di) > 1 or abs(dj) > 1 or (di == 0 and dj == 0): return
        if abs(di) == 1 and abs(dj) == 1 and not has_diagonals(src_i, src_j): return
        if self.get_piece_at(dest_i, dest_j) is not None: return # Case occupée

        # Effectuer le déplacement
        self.selected_piece.move_to(dest_i, dest_j)
        
        # Vérifier les prises (Équivalent de prise_cont.js et prise_abso.js)
        self.pending_contact = self.get_captures(dest_i, dest_j, di, dj) # Prise par approche
        self.pending_abso = self.get_captures(src_i, src_j, -di, -dj)    # Prise par recul

        # Gestion de la suppression (Équivalent de controle_prise.js)
        if self.pending_contact and self.pending_abso:
            self.state = "CHOOSING_CAPTURE"
        elif self.pending_contact:
            self.remove_pieces(self.pending_contact)
            self.end_turn()
        elif self.pending_abso:
            self.remove_pieces(self.pending_abso)
            self.end_turn()
        else:
            self.end_turn()

    def get_captures(self, start_i, start_j, step_i, step_j):
        captures = []
        curr_i = start_i + step_i
        curr_j = start_j + step_j
        
        # On continue sur la même ligne tant qu'on trouve des ennemis
        while 0 <= curr_i < ROWS and 0 <= curr_j < COLS:
            piece = self.get_piece_at(curr_i, curr_j)
            if piece and piece.color_origine != self.current_color:
                captures.append(piece)
                curr_i += step_i
                curr_j += step_j
            else:
                break
        return captures

    def remove_pieces(self, pieces_to_remove):
        for p in pieces_to_remove:
            if p in self.pieces:
                self.pieces.remove(p)

    def end_turn(self):
        # Désélection
        if self.selected_piece:
            self.selected_piece.deselect()
            self.selected_piece = None
        
        # Changement de joueur
        if self.current_player == "player1":
            self.current_player = "player2"
            self.current_color = GREEN
        else:
            self.current_player = "player1"
            self.current_color = RED

        # Vérifier la victoire (Équivalent de winer())
        red_count = sum(1 for p in self.pieces if p.color_origine == RED)
        green_count = sum(1 for p in self.pieces if p.color_origine == GREEN)
        
        if red_count == 0 or green_count == 0:
            self.state = "GAME_OVER"

# --- BOUCLE PRINCIPALE ---
def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Fanorona-tsivy")
    clock = pygame.time.Clock()
    game = Game()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_x, mouse_y = event.pos
                game.handle_click(mouse_x, mouse_y)
                
            elif event.type == pygame.KEYDOWN and game.state == "CHOOSING_CAPTURE":
                # Équivalent du "confirm()" JS pour choisir entre contact et absorption
                if event.key == pygame.K_c:
                    game.remove_pieces(game.pending_contact)
                    game.state = "PLAYING"
                    game.end_turn()
                elif event.key == pygame.K_a:
                    game.remove_pieces(game.pending_abso)
                    game.state = "PLAYING"
                    game.end_turn()

        game.draw_board(screen)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()