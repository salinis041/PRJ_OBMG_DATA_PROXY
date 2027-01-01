
from datetime import date, time

from flask import Blueprint, jsonify, request

from data_proxy.auth.jwt_auth import require_scope
from data_proxy.repository import appointment_repository


appointment_api = Blueprint(
    "appointment_api",
    __name__,
    url_prefix="/internal/v1/appointments"
)


def serialize_value(value):
    if isinstance(value, (date, time)):
        return value.isoformat()
    return value


def serialize_row(row):
    if row is None:
        return None
    return {
        key: serialize_value(value)
        for key, value in row.items()
    }


def prepare_appointment_data(data):
    data = dict(data)

    date_value = data.get("date")
    time_value = data.get("time")

    if isinstance(date_value, str) and date_value:
        data["date"] = date.fromisoformat(date_value)

    if isinstance(time_value, str) and time_value:
        data["time"] = time.fromisoformat(time_value)

    return data


@appointment_api.route("/providers", methods=["GET"])
@require_scope("dp.appointment.read")
def providers():
    rows = appointment_repository.list_providers()
    return jsonify({
        "success": True,
        "providers": [serialize_row(row) for row in rows]
    }), 200


@appointment_api.route(
    "/providers/<int:provider_uid>/specialty",
    methods=["GET"]
)
@require_scope("dp.appointment.read")
def provider_specialty(provider_uid):
    specialty = appointment_repository.get_provider_specialty(
        provider_uid
    )

    return jsonify({
        "success": True,
        "specialty": specialty
    }), 200


@appointment_api.route(
    "/providers/<int:provider_uid>/addresses",
    methods=["GET"]
)
@require_scope("dp.appointment.read")
def provider_addresses(provider_uid):
    rows = appointment_repository.list_provider_addresses(
        provider_uid
    )

    return jsonify({
        "success": True,
        "addresses": [serialize_row(row) for row in rows]
    }), 200


@appointment_api.route(
    "/providers/<int:provider_uid>/addresses/<int:pad_id>/validate",
    methods=["GET"]
)
@require_scope("dp.appointment.read")
def validate_provider_address(provider_uid, pad_id):
    valid = appointment_repository.provider_address_belongs_to_provider(
        provider_uid,
        pad_id
    )

    return jsonify({
        "success": True,
        "valid": bool(valid)
    }), 200


@appointment_api.route("/", methods=["GET"])
@require_scope("dp.appointment.read")
def appointments_list():
    acct = request.args.get("acct") or None

    rows = appointment_repository.list_appointments(acct=acct)

    return jsonify({
        "success": True,
        "appointments": [serialize_row(row) for row in rows]
    }), 200


@appointment_api.route("/<int:aid>", methods=["GET"])
@require_scope("dp.appointment.read")
def appointment_details(aid):
    row = appointment_repository.get_appointment(aid)

    if row is None:
        return jsonify({
            "success": False,
            "message": "Appointment not found."
        }), 404

    return jsonify({
        "success": True,
        "appointment": serialize_row(row)
    }), 200


def save_appointment(data, aid=None):
    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Invalid appointment data."
        }), 400

    try:
        provider_uid = int(data["provider_id"])
        pad_id = int(data["pad_id"])

        if not appointment_repository.provider_address_belongs_to_provider(
            provider_uid,
            pad_id
        ):
            return jsonify({
                "success": False,
                "message": "The selected address does not belong to this provider."
            }), 400

        prepared = prepare_appointment_data(data)

        appointment_repository.save_appointment(
            prepared,
            user_id=data.get("user_id"),
            aid=aid
        )

        return jsonify({
            "success": True,
            "message": "Appointment saved successfully."
        }), 200

    except (KeyError, TypeError, ValueError) as exc:
        return jsonify({
            "success": False,
            "message": str(exc)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to save appointment."
        }), 500


@appointment_api.route("/", methods=["POST"])
@require_scope("dp.appointment.write")
def create_appointment():
    body = request.get_json(silent=True) or {}
    return save_appointment(body.get("data"))


@appointment_api.route("/<int:aid>", methods=["PUT"])
@require_scope("dp.appointment.write")
def update_appointment(aid):
    body = request.get_json(silent=True) or {}
    return save_appointment(body.get("data"), aid=aid)
