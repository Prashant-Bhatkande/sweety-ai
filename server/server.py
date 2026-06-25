from flask import Flask, render_template, request
import memory
import brain

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user = data["message"]

    memory.save_memory("user", user)

    direct = brain.think(user)

    if direct:
        reply = direct
    elif "remember" in user.lower():
        old = memory.find_memory("favourite")

        if old:
            reply = "I remember:\n" + old[-1]
        else:
            reply = "I don't remember yet."
    else:
        reply = "I heard: " + user

    memory.save_memory(
        "sweety",
        reply
    )

    return {
        "reply": reply
    }

print("FILE LOADED")

if __name__ == "__main__":
    print("SERVER STARTING")
    app.run(
        host="0.0.0.0",
        port=5000
    )