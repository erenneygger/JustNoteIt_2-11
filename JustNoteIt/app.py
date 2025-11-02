from flask import Flask, render_template, redirect, url_for, request, session, flash
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

# -------------------- In-Memory Storage -------------------- #
users = {}
notes = []
note_counter = 1


# -------------------- Routes -------------------- #
@app.route("/", methods=["GET", "POST"])
def home():
    """Handles both login and signup"""
    global users
    if request.method == "POST":
        action = request.form.get("action")
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        full_name = request.form.get("full_name", "").strip()

        if not username or not password:
            flash("Please enter username and password.", "error")
            return redirect(url_for("home"))

        # --- SIGN UP --- #
        if action == "signup":
            password_confirm = request.form.get("password_confirm", "")
            if password != password_confirm:
                flash("Passwords do not match.", "error")
                return redirect(url_for("home"))

            if username in users:
                flash("Username already exists. Please choose another.", "error")
                return redirect(url_for("home"))

            users[username] = {
                "password": password,
                "full_name": full_name or username,
            }
            flash("Account created successfully! You can now log in.", "success")
            return redirect(url_for("home"))

        # --- SIGN IN --- #
        elif action == "signin":
            if username not in users or users[username]["password"] != password:
                flash("Invalid username or password.", "error")
                return redirect(url_for("home"))

            session["logged_in"] = True
            session["username"] = username
            session["full_name"] = users[username].get("full_name", username)
            return redirect(url_for("dashboard"))

    return render_template("home.html")


@app.route("/dashboard")
def dashboard():
    if not session.get("logged_in"):
        return redirect(url_for("home"))

    global notes
    username = session.get("full_name", session.get("username"))
    filter_type = request.args.get("filter", "all")
    search_term = request.args.get("search", "").lower()
    user = session.get("username")

    user_notes = [n for n in notes if n["user"] == user]

    if filter_type == "favorites":
        filtered = [n for n in user_notes if n["favorite"]]
    elif filter_type == "archived":
        filtered = [n for n in user_notes if n["archived"]]
    else:
        filtered = [n for n in user_notes if not n["archived"]]

    if search_term:
        filtered = [n for n in filtered if search_term in n["content"].lower()]

    return render_template(
        "dashboard.html",
        notes=filtered,
        username=username,
        current_filter=filter_type,
    )


@app.route("/add_note", methods=["GET", "POST"])
def add_note():
    global notes, note_counter
    if not session.get("logged_in"):
        return redirect(url_for("home"))

    if request.method == "POST":
        content = request.form.get("content", "").strip()
        if content:
            notes.append(
                {
                    "id": note_counter,
                    "user": session["username"],
                    "content": content,
                    "favorite": False,
                    "archived": False,
                    "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
                }
            )
            note_counter += 1
            flash("Note added successfully!", "success")
            return redirect(url_for("dashboard"))
    return render_template("add_note.html", note=None)


@app.route("/edit_note/<int:note_id>", methods=["GET", "POST"])
def edit_note(note_id):
    if not session.get("logged_in"):
        return redirect(url_for("home"))

    global notes
    note_to_edit = next(
        (n for n in notes if n["id"] == note_id and n["user"] == session["username"]),
        None,
    )

    if not note_to_edit:
        flash("Note not found.", "error")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        content = request.form.get("content", "").strip()
        if content:
            note_to_edit["content"] = content
            flash("Note updated successfully!", "success")
            return redirect(url_for("dashboard"))

    return render_template("add_note.html", note=note_to_edit)


@app.route("/view_note/<int:note_id>")
def view_note(note_id):
    if not session.get("logged_in"):
        return redirect(url_for("home"))

    for note in notes:
        if note["id"] == note_id and note["user"] == session["username"]:
            return render_template("view_note.html", note=note)
    flash("Note not found.", "error")
    return redirect(url_for("dashboard"))


@app.route("/delete_note/<int:note_id>")
def delete_note(note_id):
    global notes
    notes = [
        n
        for n in notes
        if not (n["id"] == note_id and n["user"] == session["username"])
    ]
    flash("Note deleted.", "success")
    return redirect(url_for("dashboard"))


@app.route("/favorite/<int:note_id>")
def favorite(note_id):
    for n in notes:
        if n["id"] == note_id and n["user"] == session["username"]:
            n["favorite"] = not n["favorite"]
    return redirect(url_for("dashboard"))


@app.route("/archive/<int:note_id>")
def archive(note_id):
    for n in notes:
        if n["id"] == note_id and n["user"] == session["username"]:
            n["archived"] = not n["archived"]
    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.clear()
    flash("You’ve been logged out.", "info")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
