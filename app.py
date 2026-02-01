from flask import Flask, request, render_template_string, redirect
import sqlite3
import unicodedata

DB_PATH = "pelates.db"

app = Flask(__name__)

def norm(s: str) -> str:
    s = s.strip().upper()
    # για ασφάλεια, αφαιρούμε τόνους (παρότι είπες ότι θα γράφουν χωρίς)
    s = "".join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn")
    return s

HTML = """
<!doctype html>
<html lang="el">
<head>
  <meta charset="utf-8">
  <title>Αναζήτηση Δικαστικής Απόφασης</title>
</head>
<body>
  <h2>Αναζήτηση</h2>

  <form method="post">
    <label>ΕΠΙΘΕΤΟ:</label><br>
    <input name="surname" required><br><br>

    <label>ΟΝΟΜΑ:</label><br>
    <input name="name" required><br><br>

    <label>ΠΑΤΡΩΝΥΜΟ:</label><br>
    <input name="father" required><br><br>

    <button type="submit">ΑΝΑΖΗΤΗΣΗ</button>
  </form>

  {% if result %}
    <hr>
    <h3>ΑΠΟΤΕΛΕΣΜΑ</h3>
    <p><strong>ΑΡΙΘΜΟΣ ΔΙΚΑΣΤΙΚΗΣ ΑΠΟΦΑΣΗΣ:</strong> {{ result.decision_no }}</p>

    {% if result.file_id %}
      <a href="/download/{{ result.file_id }}">
        <button>ΛΗΨΗ ΑΡΧΕΙΟΥ</button>
      </a>
    {% else %}
      <p><em>Δεν υπάρχει διαθέσιμο αρχείο για λήψη.</em></p>
    {% endif %}
  {% endif %}

  {% if error %}
    <hr>
    <p style="color:red;"><strong>{{ error }}</strong></p>
  {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def search():
    if request.method == "POST":
        surname = norm(request.form["surname"])
        name = norm(request.form["name"])
        father = norm(request.form["father"])

        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute("""
            SELECT decision_no, drive_file_id
            FROM plaintiffs
            WHERE surname = ? AND name = ? AND father = ?
            LIMIT 1
        """, (surname, name, father))

        row = cur.fetchone()
        conn.close()

        if not row:
            return render_template_string(HTML, error="ΔΕΝ ΒΡΕΘΗΚΕ ΚΑΤΑΧΩΡΗΣΗ")

        return render_template_string(
            HTML,
            result={"decision_no": row["decision_no"], "file_id": row["drive_file_id"]}
        )

    return render_template_string(HTML)

@app.route("/download/<file_id>")
def download(file_id):
    # direct download
    return redirect(f"https://drive.google.com/uc?export=download&id={file_id}", code=302)

if __name__ == "__main__":
    app.run(debug=True)
