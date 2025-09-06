from flask import Flask, session

app = Flask(__name__)
app.config['SECRET_KEY'] = "supersecretkey"

@app.route('/set')
def set_session():
    session['username'] = 'Shatrughan'
    return "Session set!"

@app.route('/get')
def get_session():
    return f"Hello {session.get('username', 'Guest')}"
