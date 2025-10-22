import streamlit as st
import chess, chess.svg, chess.pgn, chess.engine
from chess_agent import ChessAgent, evaluate_board
import time, io, json, os

st.set_page_config(page_title="Browser Chess AI — Enhanced", layout="wide")

st.title("Chess vs AI — Enhanced")
st.write("Play against an improved Python chess agent. Features: PGN save/load/export, optional Stockfish integration, improved evaluation, opening book, and more.")

# --- session init ---
if "board" not in st.session_state:
    st.session_state.board = chess.Board()
if "agent" not in st.session_state:
    st.session_state.agent = ChessAgent()
if "pgn" not in st.session_state:
    st.session_state.pgn = None
if "history" not in st.session_state:
    st.session_state.history = []

# layout
col1, col2 = st.columns([2,1])

with col1:
    st.subheader("Board")
    # render SVG board
    board_svg = chess.svg.board(st.session_state.board, size=560)
    st.components.v1.html(board_svg, height=600)
    st.write("FEN:", st.session_state.board.fen())

    st.subheader("Moves (click from & to)")
    squares = [chess.square_name(sq) for sq in chess.SQUARES]
    c1, c2, c3 = st.columns([1,1,1])
    from_sq = c1.selectbox("From", [""]+squares, index=0, key="from_sq")
    to_sq = c2.selectbox("To", [""]+squares, index=0, key="to_sq")
    if c3.button("Play Move"):
        try:
            if from_sq and to_sq:
                uci = from_sq + to_sq
                move = chess.Move.from_uci(uci)
                if move in st.session_state.board.legal_moves:
                    st.session_state.board.push(move)
                    st.session_state.history.append(move.uci())
                else:
                    st.error("Illegal move.")
            else:
                st.error("Select both source and destination squares.")
        except Exception as e:
            st.error("Invalid move format. Use dropdowns or UCI (e2e4).")

    st.write("---")
    st.subheader("Controls")
    c_reset, c_undo, c_save, c_load = st.columns(4)
    if c_reset.button("Reset Board"):
        st.session_state.board = chess.Board()
        st.session_state.history = []
    if c_undo.button("Undo Last"):
        try:
            st.session_state.board.pop()
            if st.session_state.history:
                st.session_state.history.pop()
        except Exception:
            st.warning("Nothing to undo.")
    if c_save.button("Save PGN"):
        game = chess.pgn.Game()
        node = game
        game.setup(st.session_state.board.starting_fen)
        game.headers["Event"] = "Streamlit Chess"
        game.headers["Site"] = "Local"
        # rebuild moves from history
        b = chess.Board()
        for u in st.session_state.history:
            m = chess.Move.from_uci(u)
            node = node.add_variation(m)
            b.push(m)
        pgn_str = str(game)
        st.session_state.pgn = pgn_str
        st.success("Saved PGN to session. Use 'Export PGN' to download.")

    if c_load.button("Load PGN (from session)"):
        if st.session_state.pgn:
            # try parse and set board to last move pos
            pgn = io.StringIO(st.session_state.pgn)
            game = chess.pgn.read_game(pgn)
            board = game.board()
            hist = []
            for move in game.mainline_moves():
                board.push(move)
                hist.append(move.uci())
            st.session_state.board = board
            st.session_state.history = hist
            st.success("Loaded PGN into board.")
        else:
            st.warning("No PGN in session. Save a PGN first.")

    if c_save.button("Export PGN File"):
        if st.session_state.history:
            game = chess.pgn.Game()
            node = game
            game.headers["Event"] = "Streamlit Chess Export"
            b = chess.Board()
            for u in st.session_state.history:
                m = chess.Move.from_uci(u)
                node = node.add_variation(m)
                b.push(m)
            pgn_bytes = str(game).encode("utf-8")
            st.download_button("Download PGN", pgn_bytes, file_name="game.pgn", mime="text/plain")
        else:
            st.warning("No moves to export.")

    st.write("---")
    st.subheader("Engine & AI")
    mode = st.radio("Mode", ["Play vs Agent", "Agent vs Agent", "Play vs Stockfish (optional)"])
    depth = st.slider("AI Search Depth (agent)", 1, 5, key="depth", help="Higher = stronger but slower")
    stockfish_path = st.text_input("Stockfish Binary Path (optional, for Stockfish mode):", value="", placeholder="/usr/bin/stockfish or C:\\stockfish\\stockfish.exe")
    if st.button("AI Move (Agent)") and mode=="Play vs Agent":
        if not st.session_state.board.is_game_over():
            move = st.session_state.agent.find_best_move(st.session_state.board, depth=depth, time_limit=3.0)
            if move:
                st.session_state.board.push(move)
                st.session_state.history.append(move.uci())
                st.success(f"Agent played {move.uci()}")
            else:
                st.warning("Agent could not find a move.")
        else:
            st.info("Game over. Reset to play again.")

    if st.button("Agent vs Agent") and mode=="Agent vs Agent":
        # play one move for side to move using agent
        if not st.session_state.board.is_game_over():
            move = st.session_state.agent.find_best_move(st.session_state.board, depth=depth, time_limit=2.0)
            if move:
                st.session_state.board.push(move)
                st.session_state.history.append(move.uci())
                st.success(f"Agent played {move.uci()}")
        else:
            st.info("Game over. Reset to play again.")

    if st.button("Play vs Stockfish") and mode=="Play vs Stockfish (optional)":
        if not stockfish_path:
            st.error("Please provide Stockfish binary path to use this mode.")
        else:
            try:
                with chess.engine.SimpleEngine.popen_uci(stockfish_path) as engine:
                    # let engine play for black if it's black to move
                    if st.session_state.board.turn == chess.WHITE:
                        # user is white; get engine move for black after user's move
                        result = engine.play(st.session_state.board, chess.engine.Limit(time=0.5))
                        st.session_state.board.push(result.move)
                        st.session_state.history.append(result.move.uci())
                        st.success(f"Stockfish played {result.move.uci()}")
                    else:
                        # engine to play for white
                        result = engine.play(st.session_state.board, chess.engine.Limit(time=0.5))
                        st.session_state.board.push(result.move)
                        st.session_state.history.append(result.move.uci())
                        st.success(f"Stockfish played {result.move.uci()}")
            except Exception as e:
                st.error(f"Failed to run Stockfish: {e}")

with col2:
    st.subheader("Board Info & Evaluation")
    st.write("Turn:", "White" if st.session_state.board.turn else "Black")
    st.write("Is game over?:", st.session_state.board.is_game_over())
    st.write("Result:", st.session_state.board.result() if st.session_state.board.is_game_over() else "N/A")
    st.write("---")
    st.subheader("Evaluation (Agent)")
    eval_score = evaluate_board(st.session_state.board)
    st.write(f"Engine eval (centipawns): {eval_score}")
    st.write("---")
    st.subheader("Move History (SAN)")
    try:
        b = chess.Board()
        san_moves = []
        for uci in st.session_state.history:
            m = chess.Move.from_uci(uci)
            san = b.san(m)
            san_moves.append(san)
            b.push(m)
        st.write(", ".join(san_moves) if san_moves else "No moves yet.")
    except Exception:
        st.write(st.session_state.history)

    st.write("---")
    st.subheader("Advanced Options")
    if st.checkbox("Auto-play agent moves (after my move)", value=False):
        # if user makes a move, auto trigger agent move
        # simplistic: when there's a new move in history and it's opponent's turn
        if not st.session_state.board.is_game_over() and (len(st.session_state.history)>0):
            # if it's agent's turn
            if not st.session_state.board.turn:
                move = st.session_state.agent.find_best_move(st.session_state.board, depth=depth, time_limit=2.0)
                if move:
                    st.session_state.board.push(move)
                    st.session_state.history.append(move.uci())
                    st.success(f"Agent auto-played {move.uci()}")

st.write("---")
st.write("Notes: For mouse-driven drag-and-drop you'll need to install an optional frontend package or enable the embedded JS board. I can add a fully integrated drag-and-drop board if you'd like; it requires a little more front-end JS and a Streamlit component (I can provide that next).")
