"""
Chess game logic - handles board state, moves, and rules.
"""

class Piece:
    def __init__(self, color, piece_type):
        self.color = color  # 'white' or 'black'
        self.piece_type = piece_type  # 'K','Q','R','B','N','P'
        self.has_moved = False

    def __repr__(self):
        return f"{self.color[0].upper()}{self.piece_type}"


class ChessBoard:
    def __init__(self):
        self.board = [[None] * 8 for _ in range(8)]
        self.current_turn = 'white'
        self.selected_piece = None
        self.selected_pos = None
        self.valid_moves = []
        self.en_passant_target = None
        self.game_over = False
        self.winner = None
        self.move_history = []
        self.captured_pieces = {'white': [], 'black': []}
        self.check_status = {'white': False, 'black': False}
        self._setup_board()

    def _setup_board(self):
        # Back ranks
        order = ['R', 'N', 'B', 'Q', 'K', 'B', 'N', 'R']
        for col, piece_type in enumerate(order):
            self.board[0][col] = Piece('black', piece_type)
            self.board[7][col] = Piece('white', piece_type)
        # Pawns
        for col in range(8):
            self.board[1][col] = Piece('black', 'P')
            self.board[6][col] = Piece('white', 'P')

    def get_piece(self, row, col):
        if 0 <= row < 8 and 0 <= col < 8:
            return self.board[row][col]
        return None

    def is_valid_pos(self, row, col):
        return 0 <= row < 8 and 0 <= col < 8

    def get_raw_moves(self, row, col):
        """Get all raw moves (before checking for check)."""
        piece = self.board[row][col]
        if not piece:
            return []
        moves = []
        r, c = row, col
        color = piece.color
        opp = 'black' if color == 'white' else 'white'

        def add_if_valid(nr, nc):
            if self.is_valid_pos(nr, nc):
                target = self.board[nr][nc]
                if target is None or target.color == opp:
                    moves.append((nr, nc))
                    return target is None
            return False

        def slide(dr, dc):
            nr, nc = r + dr, c + dc
            while self.is_valid_pos(nr, nc):
                target = self.board[nr][nc]
                if target is None:
                    moves.append((nr, nc))
                elif target.color == opp:
                    moves.append((nr, nc))
                    break
                else:
                    break
                nr += dr
                nc += dc

        pt = piece.piece_type

        if pt == 'P':
            direction = -1 if color == 'white' else 1
            start_row = 6 if color == 'white' else 1
            nr = r + direction
            if self.is_valid_pos(nr, c) and self.board[nr][c] is None:
                moves.append((nr, c))
                if r == start_row and self.board[r + 2 * direction][c] is None:
                    moves.append((r + 2 * direction, c))
            for dc in [-1, 1]:
                nc = c + dc
                if self.is_valid_pos(nr, nc):
                    target = self.board[nr][nc]
                    if target and target.color == opp:
                        moves.append((nr, nc))
                    elif (nr, nc) == self.en_passant_target:
                        moves.append((nr, nc))

        elif pt == 'N':
            for dr, dc in [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]:
                add_if_valid(r + dr, c + dc)

        elif pt == 'B':
            for dr, dc in [(-1,-1),(-1,1),(1,-1),(1,1)]:
                slide(dr, dc)

        elif pt == 'R':
            for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                slide(dr, dc)

        elif pt == 'Q':
            for dr, dc in [(-1,-1),(-1,1),(1,-1),(1,1),(-1,0),(1,0),(0,-1),(0,1)]:
                slide(dr, dc)

        elif pt == 'K':
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    add_if_valid(r + dr, c + dc)
            # Castling
            if not piece.has_moved:
                back_row = 7 if color == 'white' else 0
                if r == back_row:
                    # Kingside
                    rook = self.board[back_row][7]
                    if rook and rook.piece_type == 'R' and not rook.has_moved:
                        if all(self.board[back_row][cc] is None for cc in [5, 6]):
                            if not self._is_square_attacked(back_row, 4, opp) and \
                               not self._is_square_attacked(back_row, 5, opp) and \
                               not self._is_square_attacked(back_row, 6, opp):
                                moves.append((back_row, 6))
                    # Queenside
                    rook = self.board[back_row][0]
                    if rook and rook.piece_type == 'R' and not rook.has_moved:
                        if all(self.board[back_row][cc] is None for cc in [1, 2, 3]):
                            if not self._is_square_attacked(back_row, 4, opp) and \
                               not self._is_square_attacked(back_row, 3, opp) and \
                               not self._is_square_attacked(back_row, 2, opp):
                                moves.append((back_row, 2))

        return moves

    def _is_square_attacked(self, row, col, by_color):
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece and piece.color == by_color:
                    moves = self._raw_moves_no_castle(r, c)
                    if (row, col) in moves:
                        return True
        return False

    def _raw_moves_no_castle(self, row, col):
        """Raw moves without castling to avoid recursion."""
        piece = self.board[row][col]
        if not piece:
            return []
        moves = []
        r, c = row, col
        color = piece.color
        opp = 'black' if color == 'white' else 'white'

        def add_if_valid(nr, nc):
            if self.is_valid_pos(nr, nc):
                target = self.board[nr][nc]
                if target is None or target.color == opp:
                    moves.append((nr, nc))
                    return target is None
            return False

        def slide(dr, dc):
            nr, nc = r + dr, c + dc
            while self.is_valid_pos(nr, nc):
                target = self.board[nr][nc]
                if target is None:
                    moves.append((nr, nc))
                elif target.color == opp:
                    moves.append((nr, nc))
                    break
                else:
                    break
                nr += dr
                nc += dc

        pt = piece.piece_type
        if pt == 'P':
            direction = -1 if color == 'white' else 1
            start_row = 6 if color == 'white' else 1
            nr = r + direction
            if self.is_valid_pos(nr, c) and self.board[nr][c] is None:
                moves.append((nr, c))
                if r == start_row and self.board[r + 2 * direction][c] is None:
                    moves.append((r + 2 * direction, c))
            for dc in [-1, 1]:
                nc = c + dc
                if self.is_valid_pos(nr, nc):
                    target = self.board[nr][nc]
                    if target and target.color == opp:
                        moves.append((nr, nc))
        elif pt == 'N':
            for dr, dc in [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]:
                add_if_valid(r + dr, c + dc)
        elif pt == 'B':
            for dr, dc in [(-1,-1),(-1,1),(1,-1),(1,1)]:
                slide(dr, dc)
        elif pt == 'R':
            for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                slide(dr, dc)
        elif pt == 'Q':
            for dr, dc in [(-1,-1),(-1,1),(1,-1),(1,1),(-1,0),(1,0),(0,-1),(0,1)]:
                slide(dr, dc)
        elif pt == 'K':
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    add_if_valid(r + dr, c + dc)
        return moves

    def _find_king(self, color):
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p and p.color == color and p.piece_type == 'K':
                    return (r, c)
        return None

    def is_in_check(self, color):
        opp = 'black' if color == 'white' else 'white'
        king_pos = self._find_king(color)
        if not king_pos:
            return False
        return self._is_square_attacked(king_pos[0], king_pos[1], opp)

    def get_legal_moves(self, row, col):
        piece = self.board[row][col]
        if not piece:
            return []
        raw = self.get_raw_moves(row, col)
        legal = []
        for move in raw:
            if self._try_move_safe(row, col, move[0], move[1]):
                legal.append(move)
        return legal

    def _try_move_safe(self, fr, fc, tr, tc):
        """Check if a move leaves the current player's king in check."""
        piece = self.board[fr][fc]
        captured = self.board[tr][tc]
        ep_captured = None
        ep_pos = None

        # Simulate move
        self.board[tr][tc] = piece
        self.board[fr][fc] = None

        # En passant capture simulation
        if piece.piece_type == 'P' and (tr, tc) == self.en_passant_target:
            ep_row = fr
            ep_col = tc
            ep_captured = self.board[ep_row][ep_col]
            ep_pos = (ep_row, ep_col)
            self.board[ep_row][ep_col] = None

        in_check = self.is_in_check(piece.color)

        # Undo
        self.board[fr][fc] = piece
        self.board[tr][tc] = captured
        if ep_captured and ep_pos:
            self.board[ep_pos[0]][ep_pos[1]] = ep_captured

        return not in_check

    def make_move(self, fr, fc, tr, tc):
        """Execute a legal move."""
        piece = self.board[fr][fc]
        if not piece:
            return False

        legal = self.get_legal_moves(fr, fc)
        if (tr, tc) not in legal:
            return False

        captured = self.board[tr][tc]
        move_notation = self._get_notation(fr, fc, tr, tc, captured)

        # En passant
        if piece.piece_type == 'P' and (tr, tc) == self.en_passant_target:
            ep_captured = self.board[fr][tc]
            self.captured_pieces[piece.color].append(ep_captured)
            self.board[fr][tc] = None

        # Update en passant target
        if piece.piece_type == 'P' and abs(tr - fr) == 2:
            self.en_passant_target = ((fr + tr) // 2, fc)
        else:
            self.en_passant_target = None

        # Castling
        if piece.piece_type == 'K' and abs(tc - fc) == 2:
            back_row = fr
            if tc == 6:  # Kingside
                self.board[back_row][5] = self.board[back_row][7]
                self.board[back_row][7] = None
                if self.board[back_row][5]:
                    self.board[back_row][5].has_moved = True
            elif tc == 2:  # Queenside
                self.board[back_row][3] = self.board[back_row][0]
                self.board[back_row][0] = None
                if self.board[back_row][3]:
                    self.board[back_row][3].has_moved = True

        if captured:
            self.captured_pieces[piece.color].append(captured)

        self.board[tr][tc] = piece
        self.board[fr][fc] = None
        piece.has_moved = True

        # Pawn promotion (auto-queen for now, handled in GUI)
        promotion = False
        if piece.piece_type == 'P' and (tr == 0 or tr == 7):
            promotion = True

        self.move_history.append(move_notation)

        # Switch turns
        self.current_turn = 'black' if self.current_turn == 'white' else 'white'

        # Update check status
        self.check_status['white'] = self.is_in_check('white')
        self.check_status['black'] = self.is_in_check('black')

        # Check for checkmate/stalemate
        self._check_game_over()

        return True, promotion, (tr, tc)

    def promote_pawn(self, row, col, piece_type):
        piece = self.board[row][col]
        if piece and piece.piece_type == 'P':
            color = piece.color
            self.board[row][col] = Piece(color, piece_type)
            self.board[row][col].has_moved = True

    def _check_game_over(self):
        color = self.current_turn
        all_moves = []
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p and p.color == color:
                    all_moves.extend(self.get_legal_moves(r, c))

        if not all_moves:
            self.game_over = True
            if self.is_in_check(color):
                self.winner = 'black' if color == 'white' else 'white'
            else:
                self.winner = 'draw'

    def _get_notation(self, fr, fc, tr, tc, captured):
        cols = 'abcdefgh'
        rows = '87654321'
        piece = self.board[fr][fc]
        pt = piece.piece_type if piece.piece_type != 'P' else ''
        cap = 'x' if captured else ''
        if piece.piece_type == 'P' and captured:
            pt = cols[fc]
        return f"{pt}{cap}{cols[tc]}{rows[tr]}"

    def get_all_legal_moves(self, color):
        moves = []
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p and p.color == color:
                    for move in self.get_legal_moves(r, c):
                        moves.append(((r, c), move))
        return moves