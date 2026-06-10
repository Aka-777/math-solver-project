import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for
import os
import pytesseract
from PIL import Image
from sympy import symbols, Eq, solve

app = Flask(__name__)

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


def save_to_history(equation, answer, source):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equation TEXT,
            answer TEXT,
            source TEXT,
            date TEXT
        )
    ''')

    cursor.execute('''
        INSERT INTO history (equation, answer, source, date)
        VALUES (?, ?, ?, ?)
    ''', (equation, str(answer), source, datetime.now().strftime("%d/%m/%Y %H:%M")))

    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files.get('file')

    if file and file.filename != '':
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        try:
            image = Image.open(filepath)
            text = pytesseract.image_to_string(image)
            text = text.strip()

            x = symbols('x')

            if '=' in text:
                left, right = text.split('=')
                eq = Eq(eval(left), eval(right))
                answer = solve(eq, x)
            else:
                answer = eval(text)

            save_to_history(text, answer, "foto")

            return render_template(
                'result.html',
                filename=file.filename,
                extracted_text=text,
                answer=answer
            )

        except:
            return render_template(
                'result.html',
                filename=file.filename,
                error="De tekst uit de foto kon niet goed gelezen worden. Voeg een duidelijkere foto toe."
            )

    return "Geen bestand gekozen"

    return "Geen bestand gekozen"

@app.route('/solve_text', methods=['POST'])
def solve_text():
    equation = request.form.get('equation')

    try:
        x = symbols('x')
        if '=' in equation:
            left, right = equation.split('=')
            eq = Eq(eval(left), eval(right))
            answer = solve(eq, x)
        else:
            answer = eval(equation)

        save_to_history(equation, answer, "tekst")

        return render_template(
            'result.html',
            equation=equation,
            answer=answer
        )

    except:
        return render_template(
            'result.html',
            equation=equation,
            error="Ongeldige vergelijking. Probeer opnieuw."
        )

@app.route('/result')
def result():
    filename = request.args.get('filename')
    return render_template('result.html', filename=filename)

@app.route('/history')
def history():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equation TEXT,
            answer TEXT,
            source TEXT,
            date TEXT
        )
    ''')

    cursor.execute('SELECT equation, answer, source, date FROM history ORDER BY id DESC')
    rows = cursor.fetchall()
    conn.close()

    return render_template('history.html', rows=rows)

@app.route('/clear_history', methods=['POST'])
def clear_history():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM history')
    conn.commit()
    conn.close()

    return redirect(url_for('history'))

@app.route('/about')
def about():
    return render_template('about.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0',port=8100,debug=True)