
from flask import Blueprint, jsonify, request

from data_proxy.auth.jwt_auth import require_scope
from data_proxy.repository.user_master_repository import (
    list_users,
    get_user,
    create_user,
    update_user,
)


user_master_api = Blueprint(
    "user_master_api",
    __name__,
    url_prefix="/internal/v1/users"
)


@user_master_api.route("/", methods=["GET"])
@require_scope("dp.user_master.read")
def users_list():
    users = list_users()

    return jsonify({
        "success": True,
        "users": users
    }), 200


@user_master_api.route("/<int:uid>", methods=["GET"])
@require_scope("dp.user_master.read")
def user_details(uid):
    user = get_user(uid)

    if user is None:
        return jsonify({
            "success": False,
            "message": "User not found."
        }), 404

    return jsonify({
        "success": True,
        "user": user
    }), 200


@user_master_api.route("/", methods=["POST"])
@require_scope("dp.user_master.write")
def create_user_route():
    body = request.get_json(silent=True) or {}
    data = body.get("data")

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Invalid user data."
        }), 400

    try:
        uid = create_user(data)

        return jsonify({
            "success": True,
            "message": "User created successfully.",
            "uid": uid
        }), 201

    except ValueError as exc:
        return jsonify({
            "success": False,
            "message": str(exc)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to create user."
        }), 500


@user_master_api.route("/<int:uid>", methods=["PUT"])
@require_scope("dp.user_master.write")
def update_user_route(uid):
    body = request.get_json(silent=True) or {}
    data = body.get("data")

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Invalid user data."
        }), 400

    try:
        updated_uid = update_user(uid, data)

        return jsonify({
            "success": True,
            "message": "User updated successfully.",
            "uid": updated_uid
        }), 200

    except ValueError as exc:
        return jsonify({
            "success": False,
            "message": str(exc)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to update user."
        }), 500
