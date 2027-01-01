from datetime import date
from flask import Blueprint, jsonify, request
from data_proxy.auth.jwt_auth import require_scope
from data_proxy.repository.available_details_repository import (
    get_active_facilities,
    get_available_details_page,
    get_available_visit,
    get_full_remote_visit,
)

from data_proxy.repository.visits_repository import (
    visit_exists,
    insert_visit,
    update_visit,
)


available_details_api = Blueprint(
    "available_details_api",
    __name__,
    url_prefix="/internal/v1/available-details"
)


def parse_date(value):
    if not value:
        return None
    return date.fromisoformat(value)


@available_details_api.route("/facilities", methods=["GET"])
@require_scope("dp.available_details.read")
def facilities():
    return jsonify({
        "success": True,
        "facilities": get_active_facilities()
    }), 200


@available_details_api.route("/visits", methods=["GET"])
@require_scope("dp.available_details.read")
def available_details():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "").strip()

    from_date = parse_date(request.args.get("from_date", ""))
    to_date = parse_date(request.args.get("to_date", ""))

    facility_codes = request.args.getlist("facility_codes")

    result = get_available_details_page(
        page=page,
        search=search,
        from_date=from_date,
        to_date=to_date,
        facility_codes=facility_codes
    )

    return jsonify({
        "success": True,
        **result
    }), 200


@available_details_api.route("/visits/<visit_id>", methods=["GET"])
@require_scope("dp.available_details.read")
def available_visit(visit_id):
    visit = get_available_visit(visit_id)

    return jsonify({
        "success": True,
        "visit": visit
    }), 200


@available_details_api.route("/visits/sync", methods=["POST"])
@require_scope("dp.available_details.write")
def sync_visit():
    payload = request.get_json(silent=True) or {}

    visit_id = str(payload.get("visit_id", "")).strip()
    action = str(payload.get("action", "")).strip().lower()

    if not visit_id:
        return jsonify({
            "success": False,
            "error": "Account Number is required."
        }), 400

    if action not in ("add", "update"):
        return jsonify({
            "success": False,
            "error": "Invalid action."
        }), 400

    data = get_full_remote_visit(visit_id)

    if not data:
        return jsonify({
            "success": False,
            "error": "The visit could not be found."
        }), 404

    account_number = data.get("Account Number")

    if not account_number:
        return jsonify({
            "success": False,
            "error": "The Account Number could not be determined."
        }), 500

    if action == "add":
        if visit_exists(account_number):
            return jsonify({
                "success": True,
                "inserted": False,
                "exists": True,
                "visit_id": account_number
            }), 200

        inserted = insert_visit(data)

        return jsonify({
            "success": True,
            "inserted": bool(inserted),
            "exists": not bool(inserted),
            "visit_id": account_number
        }), 200

    update_visit(data)

    return jsonify({
        "success": True,
        "updated": True,
        "visit_id": account_number
    }), 200
