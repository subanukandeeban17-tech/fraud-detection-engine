#starts the flask server, connects APIs, Runs the Applications. this file is the engine starter
from flask import Flask
from routes import routes
#flask=used to create APIs
#routes=imports another endpoint from the routes,py file
app = Flask(__name__)
#(__name__=tells the flask where the app is located)
app.register_blueprint(routes)
@app.route('/')
def home():
    return "Fraud Detection API is running"
#adds all api from routes.py to main app
# Debug: show all routes
@app.route('/all-routes')
def all_routes():
    output = []
    for rule in app.url_map.iter_rules():
        output.append(str(rule) + "  " + str(rule.methods))
    return "<br>".join(output)

if __name__ == '__main__':
    app.run(debug=True)