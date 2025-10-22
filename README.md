
# Enhanced Streamlit Chess App

A powerful chess application built with Streamlit featuring AI agents, Stockfish integration, and comprehensive game management.

## 🎯 Features

- **AI Chess Agent**: Play against a sophisticated Python chess AI with configurable difficulty
- **Stockfish Integration**: Optional integration with the powerful Stockfish engine
- **PGN Support**: Save, load, and export games in PGN format
- **Multiple Game Modes**: 
  - Play vs Agent
  - Agent vs Agent (watch AI play)
  - Play vs Stockfish
- **Advanced Evaluation**: Real-time position evaluation with piece-square tables
- **Opening Book**: Built-in opening repertoire
- **Game Management**: Reset, undo, and move history tracking

## 🚀 Quick Start

### Local Development

1. **Clone the repository**
   ```bash
   git clone <your-github-repo-url>
   cd chess_streamlit_app_v2
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

5. **Open your browser** to `http://localhost:8501`

### GitHub Deployment

1. **Create a new repository on GitHub**
   - Go to GitHub.com and create a new repository
   - Name it something like `chess-streamlit-app`

2. **Add remote and push**
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   git branch -M main
   git push -u origin main
   ```

3. **Deploy with Streamlit Cloud** (Recommended)
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Connect your GitHub account
   - Select your repository
   - Deploy!

## 🎮 How to Play

1. **Making Moves**: Use the dropdown selectors to choose "From" and "To" squares
2. **AI Modes**: Select your preferred game mode from the radio buttons
3. **Adjust Difficulty**: Use the slider to change AI search depth (1-5)
4. **Save Games**: Use the PGN save/load/export features to manage your games

## 🔧 Configuration

### Stockfish Setup (Optional)
- Download Stockfish from [stockfishchess.org](https://stockfishchess.org/download/)
- Provide the binary path in the UI when using Stockfish mode
- Example paths:
  - Windows: `C:\stockfish\stockfish.exe`
  - macOS: `/usr/local/bin/stockfish`
  - Linux: `/usr/bin/stockfish`

### Customization
- Modify `config.json` for AI behavior settings
- Update `opening_book.json` to add more opening lines
- Adjust evaluation parameters in `chess_agent.py`

## 📁 Project Structure

```
chess_streamlit_app_v2/
├── app.py              # Main Streamlit application
├── chess_agent.py      # AI chess engine implementation
├── config.json         # Configuration settings
├── opening_book.json   # Opening repertoire
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## 🛠️ Dependencies

- `streamlit` - Web application framework
- `python-chess` - Chess library and engine interface
- `numpy` - Numerical computations

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🎯 Future Enhancements

- Drag-and-drop chess board interface
- Tournament mode
- Chess puzzles and training
- Multiplayer support
- Mobile-responsive design

