from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "sahar_secret_key"   
 
def init_db():
    conn = sqlite3.connect("tokens.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS tokens (
            token_number INTEGER UNIQUE
        )
    """)
    conn.commit()
    conn.close()

init_db()
 
@app.route("/", methods=["GET", "POST"])
def home():
    message = ""
    total = 0
    show_list = False
    tokens = []

    conn = sqlite3.connect("tokens.db")
    c = conn.cursor()

    if request.method == "POST":

        if "add" in request.form:
            token = request.form.get("token")

            if token:
                try:
                    c.execute("INSERT INTO tokens (token_number) VALUES (?)", (token,))
                    conn.commit()
                    message = "✅ Token added successfully!"
                except sqlite3.IntegrityError:
                    message = "❌ Token already exists!"

        elif "show" in request.form:
            show_list = True

    c.execute("SELECT COUNT(*) FROM tokens")
    total = c.fetchone()[0]

    if show_list:
        c.execute("SELECT token_number FROM tokens ORDER BY token_number ASC")
        tokens = [row[0] for row in c.fetchall()]

    conn.close()

    return render_template("index.html",
                           message=message,
                           total=total,
                           show_list=show_list,
                           tokens=tokens,
                           admin=session.get("admin"))
 
@app.route("/admin", methods=["GET", "POST"])
def admin():
    error = ""

    if request.method == "POST":
        password = request.form.get("password")
 
        if password == "admin123":
            session["admin"] = True
            return redirect("/")
        else:
            error = "❌ Incorrect Password"

    return render_template("admin.html", error=error)
 
@app.route("/reset", methods=["POST"])
def reset():
    if not session.get("admin"):
        return redirect("/admin")

    conn = sqlite3.connect("tokens.db")
    c = conn.cursor()
    c.execute("DELETE FROM tokens")
    conn.commit()
    conn.close()


    return redirect("/")
 
@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)