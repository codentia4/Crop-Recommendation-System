from flask import Flask, render_template, request, redirect, session, send_file, flash
import joblib
import io
from datetime import datetime
from auth import register_user, login_user
from pdf_report import generate_pdf

app = Flask(__name__)
app.secret_key = "cropSystem#2024$secure"

model = joblib.load("model/crop_model.joblib")

CROP_EMOJI = {
    "rice": "🌾", "maize": "🌽", "chickpea": "🫘", "kidneybeans": "🫘",
    "pigeonpeas": "🌿", "mothbeans": "🌿", "mungbean": "🌿", "blackgram": "🌿",
    "lentil": "🌿", "pomegranate": "🍎", "banana": "🍌", "mango": "🥭",
    "grapes": "🍇", "watermelon": "🍉", "muskmelon": "🍈", "apple": "🍎",
    "orange": "🍊", "papaya": "🍈", "coconut": "🥥", "cotton": "🌸",
    "jute": "🌿", "coffee": "☕",
}

def get_crop_emoji(crop):
    return CROP_EMOJI.get(crop.lower(), "🌱")

# LOGIN
@app.route("/", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect("/home")
    error = None
    if request.method == "POST":
        user = login_user(request.form["email"], request.form["password"])
        if user:
            session["user_id"]  = user[0]
            session["user"]     = user[1]
            session["email"]    = user[2]
            session["location"] = user[4]
            session["username"] = user[5]
            session["history"]  = []
            return redirect("/home")
        else:
            error = "Invalid email or password. Please try again."
    return render_template("login.html", error=error)

# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        success = register_user(
            request.form["full_name"], request.form["email"],
            request.form["mobile"],   request.form["location"],
            request.form["username"], request.form["password"]
        )
        if success:
            flash("Account created! Please sign in.", "success")
            return redirect("/")
        else:
            error = "Username or email already exists. Try a different one."
    return render_template("register.html", error=error)

# HOME
@app.route("/home")
def home():
    if "user" not in session:
        return redirect("/")
    return render_template("home.html", history=session.get("history", []))

# PREDICT
@app.route("/predict", methods=["GET", "POST"])
def predict():
    if "user" not in session:
        return redirect("/")
    crop = emoji = None
    if request.method == "POST":
        try:
            n, p, k = int(request.form["N"]), int(request.form["P"]), int(request.form["K"])
            temp    = float(request.form["temperature"])
            hum     = float(request.form["humidity"])
            ph      = float(request.form["ph"])
            rain    = float(request.form["rainfall"])
            data    = [n, p, k, temp, hum, ph, rain]
            crop    = model.predict([data])[0]
            emoji   = get_crop_emoji(crop)
            session["crop"]         = crop
            session["inputs"]       = data
            session["predicted_at"] = datetime.now().strftime("%d %b %Y, %I:%M %p")
            history = session.get("history", [])
            history.insert(0, {"crop": crop, "emoji": emoji, "date": session["predicted_at"],
                                "inputs": {"N": n, "P": p, "K": k, "Temp": temp,
                                           "Humidity": hum, "pH": ph, "Rainfall": rain}})
            session["history"] = history[:5]
        except Exception as e:
            flash(f"Prediction error: {str(e)}", "danger")
    return render_template("predict.html", crop=crop, emoji=emoji,
                           inputs=session.get("inputs"),
                           predicted_at=session.get("predicted_at"))

# REPORT
@app.route("/report")
def report():
    if "crop" not in session:
        flash("Please make a prediction first.", "warning")
        return redirect("/predict")
    return render_template("report.html",
        crop=session["crop"], emoji=get_crop_emoji(session["crop"]),
        inputs=session["inputs"], user=session["user"],
        username=session["username"], location=session["location"],
        predicted_at=session.get("predicted_at", "N/A"))

# DOWNLOAD
@app.route("/download")
def download():
    if "crop" not in session:
        return redirect("/predict")
    pdf_buf = generate_pdf(
        farmer      = session["user"],
        username    = session["username"],
        location    = session["location"],
        crop        = session["crop"],
        inputs      = session["inputs"],
        predicted_at= session.get("predicted_at", "N/A")
    )
    return send_file(
        pdf_buf,
        as_attachment=True,
        download_name="crop_report.pdf",
        mimetype="application/pdf"
    )

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)