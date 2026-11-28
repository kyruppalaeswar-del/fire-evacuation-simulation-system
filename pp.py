from flask import Flask, render_template, jsonify, request
from engine import Simulator

app = Flask(__name__)
simulator = Simulator()


@app.route("/")
def home():
    return render_template("index.html")


@app.get("/api/state")
def get_state():
    return jsonify(simulator.state())


@app.post("/api/start")
def start():
    simulator.start()
    return jsonify(simulator.state())


@app.post("/api/pause")
def pause():
    simulator.pause()
    return jsonify(simulator.state())


@app.post("/api/reset")
def reset():
    simulator.reset()
    return jsonify(simulator.state())


@app.post("/api/algorithm")
def algorithm():
    data = request.get_json(silent=True) or {}
    simulator.set_algorithm(data.get("algorithm", "A*"))
    return jsonify(simulator.state())


@app.post("/api/fire")
def fire():
    data = request.get_json(silent=True) or {}
    added = simulator.add_fire(data.get("x", -1), data.get("y", -1))
    result = simulator.state()
    result["fire_added"] = added
    return jsonify(result)


@app.post("/api/tick")
def tick():
    simulator.step()
    return jsonify(simulator.state())


if __name__ == "__main__":
    app.run(debug=True)
