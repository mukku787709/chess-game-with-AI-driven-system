import chess, time, math, json, os
from functools import lru_cache

# piece values
piece_values = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000
}

# piece-square tables (simplified examples for all pieces)
pst = {
    'P': [
         0,  0,  0,  0,  0,  0,  0,  0,
         5, 10, 10,-20,-20, 10, 10,  5,
         5, -5,-10,  0,  0,-10, -5,  5,
         0,  0,  0, 20, 20,  0,  0,  0,
         5,  5, 10, 25, 25, 10,  5,  5,
        10, 10, 20, 30, 30, 20, 10, 10,
        50, 50, 50, 50, 50, 50, 50, 50,
         0,  0,  0,  0,  0,  0,  0,  0
    ],
    'N': [
        -50,-40,-30,-30,-30,-30,-40,-50,
        -40,-20,  0,  5,  5,  0,-20,-40,
        -30,  5, 10, 15, 15, 10,  5,-30,
        -30,  0, 15, 20, 20, 15,  0,-30,
        -30,  5, 15, 20, 20, 15,  5,-30,
        -30,  0, 10, 15, 15, 10,  0,-30,
        -40,-20,  0,  0,  0,  0,-20,-40,
        -50,-40,-30,-30,-30,-30,-40,-50
    ],
    'B': [
        -20,-10,-10,-10,-10,-10,-10,-20,
        -10,  5,  0,  0,  0,  0,  5,-10,
        -10, 10, 10, 10, 10, 10, 10,-10,
        -10,  0, 10, 10, 10, 10,  0,-10,
        -10,  5,  5, 10, 10,  5,  5,-10,
        -10,  0,  5, 10, 10,  5,  0,-10,
        -10,  0,  0,  0,  0,  0,  0,-10,
        -20,-10,-10,-10,-10,-10,-10,-20
    ],
    'R': [
          0,  0,  5, 10, 10,  5,  0,  0,
         -5,  0,  0,  0,  0,  0,  0, -5,
         -5,  0,  0,  0,  0,  0,  0, -5,
         -5,  0,  0,  0,  0,  0,  0, -5,
          0,  0,  0, 50, 50,  0,  0,  0,
          0,  0,  0, 50, 50,  0,  0,  0,
          5, 10, 10, 10, 10, 10, 10,  5,
          0,  0,  0,  0,  0,  0,  0,  0
    ],
    'Q': [
        -20,-10,-10, -5, -5,-10,-10,-20,
        -10,  0,  5,  0,  0,  0,  0,-10,
        -10,  5,  5,  5,  5,  5,  0,-10,
         -5,  0,  5,  5,  5,  5,  0, -5,
          0,  0,  5,  5,  5,  5,  0, -5,
        -10,  0,  5,  5,  5,  5,  0,-10,
        -10,  0,  0,  0,  0,  0,  0,-10,
        -20,-10,-10, -5, -5,-10,-10,-20
    ],
    'K': [
        -30,-40,-40,-50,-50,-40,-40,-30,
        -30,-40,-40,-50,-50,-40,-40,-30,
        -30,-40,-40,-50,-50,-40,-40,-30,
        -30,-40,-40,-50,-50,-40,-40,-30,
        -20,-30,-30,-40,-40,-30,-30,-20,
        -10,-20,-20,-20,-20,-20,-20,-10,
         20, 20,  0,  0,  0,  0, 20, 20,
         20, 30, 10,  0,  0, 10, 30, 20
    ]
}

def evaluate_board(board: chess.Board) -> int:
    # material + pst + mobility + simple king safety
    score = 0
    for piece_type in piece_values:
        for sq in board.pieces(piece_type, chess.WHITE):
            score += piece_values[piece_type]
            # add PST
            key = chess.piece_symbol(piece_type).upper()
            if key in pst:
                score += pst[key][sq]
        for sq in board.pieces(piece_type, chess.BLACK):
            score -= piece_values[piece_type]
            key = chess.piece_symbol(piece_type).upper()
            if key in pst:
                score -= pst[key][chess.square_mirror(sq)]
    # mobility
    score += 10 * (len(list(board.legal_moves)) if board.turn==chess.WHITE else -len(list(board.legal_moves)))
    # simple king safety: penalize exposed king (few pawns around)
    for color in [chess.WHITE, chess.BLACK]:
        king_sq = list(board.pieces(chess.KING, color))[0]
        pawns_around = 0
        for dx in [-1,0,1]:
            for dy in [-1,0,1]:
                try_sq = chess.square(chess.square_file(king_sq)+dx, chess.square_rank(king_sq)+dy)
                if 0 <= chess.square_file(try_sq) <=7:
                    if try_sq in board.pieces(chess.PAWN, color):
                        pawns_around += 1
        if color==chess.WHITE:
            score += 15 * pawns_around
        else:
            score -= 15 * pawns_around
    return score

class TranspositionTable:
    def __init__(self):
        self.table = {}

    def store(self, zobrist, depth, score, flag):
        self.table[zobrist] = (depth, score, flag)

    def lookup(self, zobrist, depth, alpha, beta):
        entry = self.table.get(zobrist)
        if entry is None:
            return None
        edepth, escore, eflag = entry
        if edepth >= depth:
            if eflag == 'EXACT':
                return escore
            if eflag == 'LOWERBOUND' and escore > alpha:
                alpha = escore
            if eflag == 'UPPERBOUND' and escore < beta:
                beta = escore
            if alpha >= beta:
                return escore
        return None

class ChessAgent:
    def __init__(self):
        self.tt = TranspositionTable()
        # load opening book if exists
        try:
            dirname = os.path.dirname(__file__)
            with open(os.path.join(dirname, "opening_book.json"), "r") as f:
                self.opening = json.load(f)
        except Exception:
            self.opening = {}

    def find_best_move(self, board: chess.Board, depth=3, time_limit=2.0):
        # try opening book first (by last move)
        if board.move_stack:
            last = board.move_stack[-1].uci()
            # if opening book has reply for last move
            if last in self.opening:
                replies = self.opening[last]
                for r in replies:
                    mv = chess.Move.from_uci(r)
                    if mv in board.legal_moves:
                        return mv
        # iterative deepening
        start_time = time.time()
        best = None
        for d in range(1, depth+1):
            score, move = self.alphabeta_root(board, d, start_time, time_limit)
            if move is not None:
                best = move
            if time.time() - start_time > time_limit:
                break
        return best

    def alphabeta_root(self, board, depth, start_time, time_limit):
        best_score = -999999
        best_move = None
        alpha = -999999
        beta = 999999
        for move in board.legal_moves:
            if time.time() - start_time > time_limit:
                break
            board.push(move)
            score = -self.alphabeta(board, depth-1, -beta, -alpha, start_time, time_limit)
            board.pop()
            if score > best_score:
                best_score = score
                best_move = move
            if score > alpha:
                alpha = score
        return best_score, best_move

    def alphabeta(self, board, depth, alpha, beta, start_time, time_limit):
        if time.time() - start_time > time_limit:
            return 0
        zob = board.zobrist_hash()
        tt_val = self.tt.lookup(zob, depth, alpha, beta)
        if tt_val is not None:
            return tt_val
        if depth == 0 or board.is_game_over():
            val = evaluate_board(board)
            return val
        value = -999999
        for move in board.legal_moves:
            board.push(move)
            score = -self.alphabeta(board, depth-1, -beta, -alpha, start_time, time_limit)
            board.pop()
            if score > value:
                value = score
            if value > alpha:
                alpha = value
            if alpha >= beta:
                break
        self.tt.store(zob, depth, value, 'EXACT')
        return value
