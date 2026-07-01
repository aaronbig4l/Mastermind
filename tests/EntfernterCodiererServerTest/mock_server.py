from flask import Flask, request, jsonify

app = Flask(__name__)


@app.route("/", methods=["POST"])
def move():
    daten = request.json
    print(f"Empfangen: {daten}")
    return jsonify(
        {
            "gameid": 1,
            "gamerid": daten["gamerid"],
            "positions": daten["positions"],
            "colors": daten["colors"],
            "value": "888",
        }
    )


if __name__ == "__main__":
    app.run(port=8080)
