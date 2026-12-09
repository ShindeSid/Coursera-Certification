"""
Accounts service routes
"""
from flask import jsonify
from service import app
from service.common import status


@app.route("/health")
def health():
    """Health check used by Kubernetes and load balancers"""
    return jsonify(dict(status="OK")), status.HTTP_200_OK


@app.route("/")
def index():
    """Root URL response"""
    return (
        jsonify(
            name="Accounts REST API Service",
            version="1.0",
            paths=dict(accounts="/accounts", health="/health"),
        ),
        status.HTTP_200_OK,
    )
