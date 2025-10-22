
Enhanced Streamlit Chess App
===========================

Features added in v2:
- PGN save, load, and export (downloadable PGN file)
- Improved evaluation with full piece-square tables, mobility and simple king safety
- Larger opening book (opening_book.json)
- Optional Stockfish integration: provide path to Stockfish binary in the UI to play against it
- 'Agent vs Agent' and 'Play vs Stockfish' modes

Running:
1. unzip and `cd` into the folder
2. create venv and activate
3. pip install -r requirements.txt
4. streamlit run app.py

Notes on mouse-driven drag-and-drop board:
- For a true drag-and-drop GUI you can:
  a) install a Streamlit component like 'streamlit-chessboard' (if available)
  b) or I can provide a custom Streamlit component that embeds chessboard.js and communicates moves back to Streamlit.
- Both options require small frontend JS; tell me which and I will add it next.

Stockfish:
- Download Stockfish (https://stockfishchess.org/download/) and provide the path to the binary in the UI.
- The app will use python-chess's engine API to run Stockfish locally.

