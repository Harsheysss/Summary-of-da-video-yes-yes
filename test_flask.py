from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return "Flask is working!"

if __name__ == '__main__':
    print("Starting test Flask server...")
    app.run(debug=False, host='127.0.0.1', port=5000, use_reloader=False)
    print("Server stopped")
