# Intelligent Emergency Evacuation Simulator

## Project files
- app.py: Flask web application and API routes
- engine.py: Building setup, BFS, A*, Greedy Heuristic Search and simulator
- templates/index.html: Web interface
- requirements.txt: Python dependencies

## Run locally on Windows

1. Extract this ZIP file.
2. Open PowerShell in the extracted project folder.
3. (Recommended) Create and activate a virtual environment:

   python -m venv venv
   .\venv\Scripts\Activate.ps1

4. Install dependencies:

   pip install -r requirements.txt

5. Start the application:

   python app.py

6. Open this address in your browser:

   http://127.0.0.1:5000

## Important
A* Search is recommended for a good balance of shortest-path quality and efficiency. BFS and Greedy Heuristic Search are also available. Select an algorithm before starting the simulation. Use Reset Simulation to create a fresh set of starting positions.

This project is a demonstration simulator, not a certified real-world emergency evacuation system.
