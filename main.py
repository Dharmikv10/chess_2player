"""
Chess GUI - 2 Player Chess Game using Pygame
"""

import pygame
import sys
import os
from chess_logic import ChessBoard, Piece

# ─── Constants ───────────────────────────────────────────────────────────────
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 700
BOARD_SIZE = 560
SQUARE_SIZE = BOARD_SIZE // 8
BOARD_OFFSET_X = 160
BOARD_OFFSET_Y = 70
PANEL_WIDTH = 140

# Colors - Elegant dark theme
BG_COLOR        = (18, 18, 28)
BOARD_LIGHT     = (240, 217, 181)
BOARD_DARK      = (181, 136, 99)
HIGHLIGHT_SEL   = (106, 168, 79, 180)   # green tint
HIGHLIGHT_MOVE  = (106, 168, 79, 120)
HIGHLIGHT_CHECK = (220, 50, 50, 160)
HIGHLIGHT_LAST  = (255, 255, 0, 80)
PANEL_BG        = (28, 28, 42)
PANEL_BORDER    = (60, 60, 90)
TEXT_WHITE      = (230, 230, 240)
TEXT_GRAY       = (150, 150, 170)
ACCENT          = (100, 180, 120)
ACCENT2         = (180, 120, 100)
BUTTON_HOVER    = (50, 50, 70)
SHADOW          = (10, 10, 18)

PIECE_SYMBOLS = {
    'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
}
PIECE_SYMBOLS_BLACK = {
    'K': '♚', 'Q': '♛', 'R': '♜', 'B': '♝', 'N': '♞', 'P': '♟',
}

# ─── Helper: load chess font ─────────────────────────────────────────────────
def get_piece_char(piece):
    if piece.color == 'white':
        return PIECE_SYMBOLS[piece.piece_type]
    return PIECE_SYMBOLS_BLACK[piece.piece_type]


# ─── Main Game Class ──────────────────────────────────────────────────────────
class ChessGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("♟ Chess — 2 Player")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()

        # Fonts
        self.font_title  = pygame.font.SysFont("segoeuisymbol", 28, bold=True)
        self.font_piece  = pygame.font.SysFont("segoeuisymbol", SQUARE_SIZE - 10, bold=False)
        self.font_coord  = pygame.font.SysFont("arial", 13)
        self.font_info   = pygame.font.SysFont("arial", 14, bold=True)
        self.font_small  = pygame.font.SysFont("arial", 12)
        self.font_promo  = pygame.font.SysFont("segoeuisymbol", 44, bold=False)
        self.font_btn    = pygame.font.SysFont("arial", 14, bold=True)

        self.board = ChessBoard()
        self.flipped = False  # board orientation
        self.promotion_pending = None  # (row, col, color)
        self.last_move = None   # ((fr,fc),(tr,tc))
        self.animation = None   # simple flash
        self.status_msg = ""
        self.hover_pos = None

        # Overlay surfaces
        self.sel_surface  = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
        self.sel_surface.fill(HIGHLIGHT_SEL)
        self.mv_surface   = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
        self.mv_surface.fill(HIGHLIGHT_MOVE)
        self.chk_surface  = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
        self.chk_surface.fill(HIGHLIGHT_CHECK)
        self.last_surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
        self.last_surface.fill(HIGHLIGHT_LAST)

    # ─── Coordinate helpers ───────────────────────────────────────────────────
    def board_to_screen(self, row, col):
        if self.flipped:
            col = 7 - col
            row = 7 - row
        x = BOARD_OFFSET_X + col * SQUARE_SIZE
        y = BOARD_OFFSET_Y + row * SQUARE_SIZE
        return x, y

    def screen_to_board(self, mx, my):
        col = (mx - BOARD_OFFSET_X) // SQUARE_SIZE
        row = (my - BOARD_OFFSET_Y) // SQUARE_SIZE
        if self.flipped:
            col = 7 - col
            row = 7 - row
        if 0 <= row < 8 and 0 <= col < 8:
            return row, col
        return None, None

    def is_on_board(self, mx, my):
        return (BOARD_OFFSET_X <= mx < BOARD_OFFSET_X + BOARD_SIZE and
                BOARD_OFFSET_Y <= my < BOARD_OFFSET_Y + BOARD_SIZE)

    # ─── Drawing ──────────────────────────────────────────────────────────────
    def draw_bg(self):
        self.screen.fill(BG_COLOR)
        # Subtle grid lines in bg
        for i in range(0, WINDOW_WIDTH, 40):
            pygame.draw.line(self.screen, (22, 22, 35), (i, 0), (i, WINDOW_HEIGHT))
        for j in range(0, WINDOW_HEIGHT, 40):
            pygame.draw.line(self.screen, (22, 22, 35), (0, j), (WINDOW_WIDTH, j))

    def draw_title(self):
        title = self.font_title.render("♟  CHESS", True, TEXT_WHITE)
        self.screen.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 18))

    def draw_board(self):
        # Board shadow
        shadow_rect = pygame.Rect(BOARD_OFFSET_X + 6, BOARD_OFFSET_Y + 6, BOARD_SIZE, BOARD_SIZE)
        pygame.draw.rect(self.screen, SHADOW, shadow_rect, border_radius=4)

        for row in range(8):
            for col in range(8):
                color = BOARD_LIGHT if (row + col) % 2 == 0 else BOARD_DARK
                sx, sy = self.board_to_screen(row, col)
                pygame.draw.rect(self.screen, color, (sx, sy, SQUARE_SIZE, SQUARE_SIZE))

        # Last move highlight
        if self.last_move:
            (fr, fc), (tr, tc) = self.last_move
            for r, c in [(fr, fc), (tr, tc)]:
                sx, sy = self.board_to_screen(r, c)
                self.screen.blit(self.last_surface, (sx, sy))

        # Check highlight
        for color in ['white', 'black']:
            if self.board.check_status[color]:
                king_pos = self.board._find_king(color)
                if king_pos:
                    sx, sy = self.board_to_screen(*king_pos)
                    self.screen.blit(self.chk_surface, (sx, sy))

        # Selected piece highlight
        if self.board.selected_pos:
            sr, sc = self.board.selected_pos
            sx, sy = self.board_to_screen(sr, sc)
            self.screen.blit(self.sel_surface, (sx, sy))

        # Valid move dots
        for (mr, mc) in self.board.valid_moves:
            sx, sy = self.board_to_screen(mr, mc)
            self.screen.blit(self.mv_surface, (sx, sy))
            cx, cy = sx + SQUARE_SIZE // 2, sy + SQUARE_SIZE // 2
            has_piece = self.board.get_piece(mr, mc) is not None
            if has_piece:
                pygame.draw.circle(self.screen, (*HIGHLIGHT_SEL[:3], 200), (cx, cy), SQUARE_SIZE // 2 - 4, 5)
            else:
                pygame.draw.circle(self.screen, (*HIGHLIGHT_SEL[:3], 200), (cx, cy), 10)

        # Board border
        pygame.draw.rect(self.screen, PANEL_BORDER,
                         (BOARD_OFFSET_X - 2, BOARD_OFFSET_Y - 2, BOARD_SIZE + 4, BOARD_SIZE + 4), 2, border_radius=2)

        # Coordinates
        cols_label = 'abcdefgh' if not self.flipped else 'hgfedcba'
        rows_label = '87654321' if not self.flipped else '12345678'
        for i in range(8):
            # Column letters (bottom)
            lbl = self.font_coord.render(cols_label[i], True, TEXT_GRAY)
            self.screen.blit(lbl, (BOARD_OFFSET_X + i * SQUARE_SIZE + SQUARE_SIZE // 2 - 5,
                                   BOARD_OFFSET_Y + BOARD_SIZE + 4))
            # Row numbers (left)
            lbl = self.font_coord.render(rows_label[i], True, TEXT_GRAY)
            self.screen.blit(lbl, (BOARD_OFFSET_X - 15,
                                   BOARD_OFFSET_Y + i * SQUARE_SIZE + SQUARE_SIZE // 2 - 7))

    def draw_pieces(self):
        for row in range(8):
            for col in range(8):
                piece = self.board.board[row][col]
                if piece:
                    sx, sy = self.board_to_screen(row, col)
                    char = get_piece_char(piece)
                    # Shadow
                    shadow = self.font_piece.render(char, True, (20, 20, 20))
                    self.screen.blit(shadow, (sx + 3, sy + 3))
                    # Piece
                    color = (255, 255, 255) if piece.color == 'white' else (30, 30, 30)
                    surf = self.font_piece.render(char, True, color)
                    self.screen.blit(surf, (sx + 1, sy))

    def draw_panel_left(self):
        """Left panel: captured pieces by black (black captured whites)"""
        px = 10
        py = BOARD_OFFSET_Y
        w = BOARD_OFFSET_X - 20
        h = BOARD_SIZE
        panel = pygame.Rect(px, py, w, h)
        pygame.draw.rect(self.screen, PANEL_BG, panel, border_radius=8)
        pygame.draw.rect(self.screen, PANEL_BORDER, panel, 1, border_radius=8)

        lbl = self.font_small.render("Captured", True, TEXT_GRAY)
        self.screen.blit(lbl, (px + w // 2 - lbl.get_width() // 2, py + 8))

        # Black captured (white pieces)
        lbl2 = self.font_small.render("by Black", True, ACCENT2)
        self.screen.blit(lbl2, (px + w // 2 - lbl2.get_width() // 2, py + 24))

        y_off = py + 45
        for i, p in enumerate(self.board.captured_pieces['black']):
            ch = PIECE_SYMBOLS[p.piece_type]
            s = self.font_coord.render(ch, True, (240, 240, 240))
            col_off = i % 3
            row_off = i // 3
            self.screen.blit(s, (px + 5 + col_off * 35, y_off + row_off * 20))

        mid_y = py + h // 2
        pygame.draw.line(self.screen, PANEL_BORDER, (px + 8, mid_y), (px + w - 8, mid_y))

        lbl3 = self.font_small.render("by White", True, ACCENT)
        self.screen.blit(lbl3, (px + w // 2 - lbl3.get_width() // 2, mid_y + 10))

        y_off2 = mid_y + 30
        for i, p in enumerate(self.board.captured_pieces['white']):
            ch = PIECE_SYMBOLS_BLACK[p.piece_type]
            s = self.font_coord.render(ch, True, (50, 50, 50))
            col_off = i % 3
            row_off = i // 3
            self.screen.blit(s, (px + 5 + col_off * 35, y_off2 + row_off * 20))

    def draw_panel_right(self):
        """Right panel: game info and controls"""
        px = BOARD_OFFSET_X + BOARD_SIZE + 12
        py = BOARD_OFFSET_Y
        w = WINDOW_WIDTH - px - 10
        h = BOARD_SIZE

        panel = pygame.Rect(px, py, w, h)
        pygame.draw.rect(self.screen, PANEL_BG, panel, border_radius=8)
        pygame.draw.rect(self.screen, PANEL_BORDER, panel, 1, border_radius=8)

        y = py + 12

        # Turn indicator
        turn_color = self.board.current_turn
        c = ACCENT if turn_color == 'white' else ACCENT2
        turn_text = f"{'⬜' if turn_color == 'white' else '⬛'} {turn_color.title()}'s Turn"
        lbl = self.font_info.render(turn_text, True, c)
        self.screen.blit(lbl, (px + w // 2 - lbl.get_width() // 2, y))
        y += 28

        # Check indicator
        if self.board.check_status['white']:
            msg = self.font_info.render("⚠ White in Check!", True, (220, 80, 80))
            self.screen.blit(msg, (px + w // 2 - msg.get_width() // 2, y))
        elif self.board.check_status['black']:
            msg = self.font_info.render("⚠ Black in Check!", True, (220, 80, 80))
            self.screen.blit(msg, (px + w // 2 - msg.get_width() // 2, y))
        y += 22

        pygame.draw.line(self.screen, PANEL_BORDER, (px + 8, y), (px + w - 8, y))
        y += 10

        # Move history
        hist_lbl = self.font_small.render("Move History", True, TEXT_GRAY)
        self.screen.blit(hist_lbl, (px + w // 2 - hist_lbl.get_width() // 2, y))
        y += 18

        # Show last 12 moves in 2 cols
        moves = self.board.move_history
        display_moves = moves[-24:] if len(moves) > 24 else moves
        start_num = max(1, len(moves) - 23)

        for i in range(0, len(display_moves), 2):
            move_num = start_num + i // 2
            white_m = display_moves[i] if i < len(display_moves) else ""
            black_m = display_moves[i + 1] if i + 1 < len(display_moves) else ""
            line = self.font_small.render(f"{move_num}. {white_m}  {black_m}", True, TEXT_WHITE)
            self.screen.blit(line, (px + 6, y))
            y += 16
            if y > py + h - 130:
                break

        # Buttons at bottom
        btn_y = py + h - 115
        self._draw_button("New Game", px + 8, btn_y, w - 16, 32, "new_game")
        self._draw_button("Flip Board", px + 8, btn_y + 40, w - 16, 32, "flip")
        self._draw_button("Quit", px + 8, btn_y + 80, w - 16, 28, "quit")

    def _draw_button(self, text, x, y, w, h, tag):
        mx, my = pygame.mouse.get_pos()
        hovered = x <= mx <= x + w and y <= my <= y + h
        bg = BUTTON_HOVER if hovered else (38, 38, 55)
        border = ACCENT if hovered else PANEL_BORDER
        pygame.draw.rect(self.screen, bg, (x, y, w, h), border_radius=6)
        pygame.draw.rect(self.screen, border, (x, y, w, h), 1, border_radius=6)
        lbl = self.font_btn.render(text, True, TEXT_WHITE if hovered else TEXT_GRAY)
        self.screen.blit(lbl, (x + w // 2 - lbl.get_width() // 2, y + h // 2 - lbl.get_height() // 2))

    def draw_game_over(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        self.screen.blit(overlay, (0, 0))

        box_w, box_h = 380, 200
        bx = WINDOW_WIDTH // 2 - box_w // 2
        by = WINDOW_HEIGHT // 2 - box_h // 2
        pygame.draw.rect(self.screen, (28, 28, 42), (bx, by, box_w, box_h), border_radius=16)
        pygame.draw.rect(self.screen, ACCENT, (bx, by, box_w, box_h), 2, border_radius=16)

        title_surf = self.font_title.render("Game Over", True, TEXT_WHITE)
        self.screen.blit(title_surf, (bx + box_w // 2 - title_surf.get_width() // 2, by + 24))

        if self.board.winner == 'draw':
            msg = "Stalemate — It's a Draw!"
        else:
            msg = f"{'⬜ White' if self.board.winner == 'white' else '⬛ Black'} Wins! Checkmate!"
        msg_surf = self.font_info.render(msg, True, ACCENT)
        self.screen.blit(msg_surf, (bx + box_w // 2 - msg_surf.get_width() // 2, by + 74))

        hint = self.font_small.render("Press N for New Game or Q to Quit", True, TEXT_GRAY)
        self.screen.blit(hint, (bx + box_w // 2 - hint.get_width() // 2, by + 112))

        self._draw_button("New Game", bx + 40, by + 148, 130, 36, "new_game")
        self._draw_button("Quit", bx + 210, by + 148, 130, 36, "quit")

    def draw_promotion_dialog(self):
        if not self.promotion_pending:
            return
        _, _, color = self.promotion_pending
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))

        box_w, box_h = 340, 160
        bx = WINDOW_WIDTH // 2 - box_w // 2
        by = WINDOW_HEIGHT // 2 - box_h // 2
        pygame.draw.rect(self.screen, (28, 28, 42), (bx, by, box_w, box_h), border_radius=12)
        pygame.draw.rect(self.screen, ACCENT, (bx, by, box_w, box_h), 2, border_radius=12)

        lbl = self.font_info.render("Choose Promotion Piece", True, TEXT_WHITE)
        self.screen.blit(lbl, (bx + box_w // 2 - lbl.get_width() // 2, by + 14))

        syms = PIECE_SYMBOLS if color == 'white' else PIECE_SYMBOLS_BLACK
        piece_clr = (255, 255, 255) if color == 'white' else (30, 30, 30)
        choices = ['Q', 'R', 'B', 'N']
        for i, pt in enumerate(choices):
            px = bx + 20 + i * 76
            py = by + 55
            mx, my = pygame.mouse.get_pos()
            hover = px <= mx <= px + 66 and py <= my <= py + 66
            bg = (50, 90, 60) if hover else (40, 40, 60)
            pygame.draw.rect(self.screen, bg, (px, py, 66, 66), border_radius=8)
            pygame.draw.rect(self.screen, PANEL_BORDER, (px, py, 66, 66), 1, border_radius=8)
            sym = self.font_promo.render(syms[pt], True, piece_clr)
            self.screen.blit(sym, (px + 33 - sym.get_width() // 2, py + 33 - sym.get_height() // 2))
        self.promotion_pieces_rects = [
            pygame.Rect(bx + 20 + i * 76, by + 55, 66, 66) for i in range(4)
        ]

    # ─── Button hit detection ─────────────────────────────────────────────────
    def _get_button_rect(self, tag):
        px = BOARD_OFFSET_X + BOARD_SIZE + 12
        py = BOARD_OFFSET_Y
        w = WINDOW_WIDTH - px - 10
        h = BOARD_SIZE
        btn_y = py + h - 115
        if tag == "new_game":
            return pygame.Rect(px + 8, btn_y, w - 16, 32)
        elif tag == "flip":
            return pygame.Rect(px + 8, btn_y + 40, w - 16, 32)
        elif tag == "quit":
            return pygame.Rect(px + 8, btn_y + 80, w - 16, 28)
        return None

    def _get_gameover_button(self, tag):
        box_w = 380
        bx = WINDOW_WIDTH // 2 - box_w // 2
        by = WINDOW_HEIGHT // 2 - 100
        if tag == "new_game":
            return pygame.Rect(bx + 40, by + 148, 130, 36)
        elif tag == "quit":
            return pygame.Rect(bx + 210, by + 148, 130, 36)

    # ─── Input handling ───────────────────────────────────────────────────────
    def handle_click(self, mx, my):
        # Promotion dialog active
        if self.promotion_pending:
            choices = ['Q', 'R', 'B', 'N']
            for i, rect in enumerate(getattr(self, 'promotion_pieces_rects', [])):
                if rect.collidepoint(mx, my):
                    row, col, color = self.promotion_pending
                    self.board.promote_pawn(row, col, choices[i])
                    self.promotion_pending = None
                    self.board.check_status['white'] = self.board.is_in_check('white')
                    self.board.check_status['black'] = self.board.is_in_check('black')
                    self.board._check_game_over()
            return

        # Game over overlay buttons
        if self.board.game_over:
            if self._get_gameover_button("new_game").collidepoint(mx, my):
                self.new_game()
            elif self._get_gameover_button("quit").collidepoint(mx, my):
                pygame.quit(); sys.exit()
            return

        # Side panel buttons
        for tag in ["new_game", "flip", "quit"]:
            rect = self._get_button_rect(tag)
            if rect and rect.collidepoint(mx, my):
                if tag == "new_game":
                    self.new_game()
                elif tag == "flip":
                    self.flipped = not self.flipped
                elif tag == "quit":
                    pygame.quit(); sys.exit()
                return

        # Board clicks
        if not self.is_on_board(mx, my):
            return

        row, col = self.screen_to_board(mx, my)
        if row is None:
            return

        piece = self.board.get_piece(row, col)

        if self.board.selected_pos is None:
            # Select piece
            if piece and piece.color == self.board.current_turn:
                self.board.selected_pos = (row, col)
                self.board.valid_moves = self.board.get_legal_moves(row, col)
        else:
            sr, sc = self.board.selected_pos
            if (row, col) in self.board.valid_moves:
                # Make the move
                result = self.board.make_move(sr, sc, row, col)
                if result:
                    _, promotion, dest = result
                    self.last_move = ((sr, sc), (row, col))
                    if promotion:
                        self.promotion_pending = (dest[0], dest[1], 
                            'white' if self.board.current_turn == 'black' else 'black')
            elif piece and piece.color == self.board.current_turn:
                # Re-select
                self.board.selected_pos = (row, col)
                self.board.valid_moves = self.board.get_legal_moves(row, col)
                return
            self.board.selected_pos = None
            self.board.valid_moves = []

    def new_game(self):
        self.board = ChessBoard()
        self.last_move = None
        self.promotion_pending = None

    # ─── Main loop ────────────────────────────────────────────────────────────
    def run(self):
        while True:
            self.clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_n:
                        self.new_game()
                    elif event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    elif event.key == pygame.K_f:
                        self.flipped = not self.flipped

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.handle_click(*event.pos)

            # Draw everything
            self.draw_bg()
            self.draw_title()
            self.draw_board()
            self.draw_pieces()
            self.draw_panel_left()
            self.draw_panel_right()

            if self.board.game_over:
                self.draw_game_over()
            elif self.promotion_pending:
                self.draw_promotion_dialog()

            pygame.display.flip()


# ─── Entry point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    game = ChessGame()
    game.run()