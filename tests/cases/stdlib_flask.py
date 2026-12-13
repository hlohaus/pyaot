from flask import Flask, jsonify, redirect, render_template_string, request

fapp = Flask(__name__)


@fapp.route("/hello/<name>")
def hello(name):
    return jsonify({"hello": name, "q": request.args.get("q", "")})


@fapp.route("/submit", methods=["POST"])
def submit():
    data = request.get_json()
    return {"sum": data["a"] + data["b"]}, 201


@fapp.route("/old")
def old():
    return redirect("/hello/world")


@fapp.route("/tpl")
def tpl():
    return render_template_string("Hi {{ name }}!", name="bob")


client = fapp.test_client()
resp = client.get("/hello/alice?q=z")
print("flask-hello", resp.status_code, resp.get_json())
resp = client.post("/submit", json={"a": 2, "b": 3})
print("flask-submit", resp.status_code, resp.get_json())
resp = client.get("/old")
print("flask-redirect", resp.status_code, resp.headers.get("Location"))
resp = client.get("/tpl")
print("flask-tpl", resp.status_code, resp.get_data(as_text=True))
resp = client.get("/missing")
print("flask-404", resp.status_code)

