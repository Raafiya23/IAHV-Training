from flask import Flask, request, jsonify

from mypack.calculations import add, sub

app = Flask(__name__)

@app.route('/')
def welcome():
    return 'This is Welcome Page. You can use calculator'

# @app.route('/sayhi')
# def say_hi():
#     return 'Hi there'
#
# @app.route('/add')
# def add():
#     return str(5+6)

@app.route('/addn')
def addn():
    n1 = int(request.args.get('n1'))
    n2 = int(request.args.get('n2'))

    result = add(n1,n2)
    return jsonify({
        "operation": "addition",
        "number1": n1,
        "number2": n2,
        "result": result
    })

@app.route('/subn')
def subn():
    n1 = int(request.args.get('n1'))
    n2 = int(request.args.get('n2'))

    result = sub(n1,n2)
    return jsonify({
        "operation": "subtraction",
        "number1": n1,
        "number2": n2,
        "result": result
    })

if __name__ == '__main__':
    app.run(debug=True)