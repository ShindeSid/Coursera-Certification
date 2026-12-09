"""
Accounts service routes
"""
from flask import jsonify, make_response, request, abort
from service import app
from service.common import status
from service.models import Account


def check_content_type(media_type):
    """Abort with 415 unless the request has the given Content-Type"""
    content_type = request.headers.get("Content-Type")
    if content_type and content_type.startswith(media_type):
        return
    app.logger.error("Invalid Content-Type: %s", content_type)
    abort(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, f"Content-Type must be {media_type}")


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


@app.route("/accounts", methods=["GET"])
def list_accounts():
    """List all Accounts"""
    app.logger.info("Request to list Accounts")
    accounts = [account.serialize() for account in Account.all()]
    return jsonify(accounts), status.HTTP_200_OK


@app.route("/accounts", methods=["POST"])
def create_accounts():
    """Create a new Account from the JSON body"""
    app.logger.info("Request to create an Account")
    check_content_type("application/json")
    account = Account()
    account.deserialize(request.get_json())
    account.create()
    location_url = f"/accounts/{account.id}"
    return make_response(jsonify(account.serialize()), status.HTTP_201_CREATED, {"Location": location_url})


@app.route("/accounts/<int:account_id>", methods=["GET"])
def get_accounts(account_id):
    """Read a single Account"""
    app.logger.info("Request to read Account %s", account_id)
    account = Account.find(account_id)
    if not account:
        abort(status.HTTP_404_NOT_FOUND, f"Account with id [{account_id}] could not be found.")
    return jsonify(account.serialize()), status.HTTP_200_OK


@app.route("/accounts/<int:account_id>", methods=["PUT"])
def update_accounts(account_id):
    """Update an existing Account from the JSON body"""
    app.logger.info("Request to update Account %s", account_id)
    check_content_type("application/json")
    account = Account.find(account_id)
    if not account:
        abort(status.HTTP_404_NOT_FOUND, f"Account with id [{account_id}] could not be found.")
    account.deserialize(request.get_json())
    account.id = account_id
    account.update()
    return jsonify(account.serialize()), status.HTTP_200_OK


@app.route("/accounts/<int:account_id>", methods=["DELETE"])
def delete_accounts(account_id):
    """Delete an Account (idempotent: 204 even if it was already gone)"""
    app.logger.info("Request to delete Account %s", account_id)
    account = Account.find(account_id)
    if account:
        account.delete()
    return "", status.HTTP_204_NO_CONTENT
