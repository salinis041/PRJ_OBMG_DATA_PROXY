from flask import Blueprint, jsonify, request
from data_proxy.repository.provider_repository import(get_specialty_list)
from data_proxy.repository.patient_repository import (
    get_coorpathome,get_patientVisit
,get_patVisitDetails,get_EncTask_list,get_EncTask_count,get_EnTaskVIdList
,get_EnTaskList_TId,update_ETask,Schedule_ETask,SchAppoimnt_ETask,ConfirmApoimnt_ETask
,get_Task_CmntList_Vistid,get_EnTaskListMRN,add_comment,get_patients
)

from data_proxy.auth.jwt_auth import require_scope
patcoordi_api = Blueprint(
    "patcoordi_api",
    __name__,
    url_prefix="/internal/v1/patcoordis"
)
@patcoordi_api.route(
    "/patcordinatlist",
    methods=["GET"]
)
@require_scope("dp.patcoordi.read")
def get_patCordinat_list():

    details = get_coorpathome()

    return jsonify({
        "success": True,
        "details": details
    })
@patcoordi_api.route("/<int:visit_id>", methods=["GET"])
@require_scope("dp.patcoordi.read")
def get_patCordinat_Visit(visit_id):

    details = get_patientVisit(visit_id)

    return jsonify({
        "success": True,
        "details": details
    })
@patcoordi_api.route("/get-patVisitDetails/<int:visit_id>", methods=["GET"])
@require_scope("dp.patcoordi.read")
def get_patVisit(visit_id):

    details = get_patVisitDetails(visit_id)

    return jsonify({
        "success": True,
        "details": details
    })
@patcoordi_api.route(
    "/user-list",
    methods=["GET"]
)
@require_scope("dp.provider.read")
def user_list():

    details = get_specialty_list()

    return jsonify({
        "success": True,
        "details": details
    })
# -------------------------------------------------
# Get tasks using MRN and Visit
# -------------------------------------------------
@patcoordi_api.route("/tasks/by-visit", methods=["GET"])
@require_scope("dp.task.read")
def get_tasks_by_visit():

    mrn = request.args.get("mrn")
    vist = request.args.get("vist")

    details = get_EncTask_list(mrn, vist)

    return jsonify({
        "success": True,
        "details": details
    }), 200


# -------------------------------------------------
# Get task count using Visit
# -------------------------------------------------
@patcoordi_api.route("/tasks/count", methods=["GET"])
@require_scope("dp.task.read")
def get_tasks_count():

    vist = request.args.get("vist")

    count = get_EncTask_count(vist)

    return jsonify({
        "success": True,
        "count": count
    }), 200


# -------------------------------------------------
# Get tasks using Visit ID
# -------------------------------------------------
@patcoordi_api.route("/tasks/by-visit-id", methods=["GET"])
@require_scope("dp.task.read")
def get_tasks_by_visit_id():

    vist = request.args.get("vist")

    details = get_EnTaskVIdList(vist)

    return jsonify({
        "success": True,
        "details": details
    }), 200


# -------------------------------------------------
# Get task using Task ID
# -------------------------------------------------
@patcoordi_api.route("/tasks/by-id", methods=["GET"])
@require_scope("dp.task.read")
def get_tasks_by_id():

    TId = request.args.get("TId")

    details = get_EnTaskList_TId(TId)

    return jsonify({
        "success": True,
        "details": details
    }), 200


# -------------------------------------------------
# Get task comments using Task ID
# -------------------------------------------------
@patcoordi_api.route("/tasks/comments", methods=["GET"])
@require_scope("dp.task.read")
def get_task_comments():

    TId = request.args.get("TId")

    details = get_Task_CmntList_Vistid(TId)

    return jsonify({
        "success": True,
        "details": details
    }), 200


# -------------------------------------------------
# Get tasks using MRN / Visit
# -------------------------------------------------
@patcoordi_api.route("/tasks/by-mrn", methods=["GET"])
@require_scope("dp.task.read")
def get_tasks_by_mrn():

    Visit = request.args.get("Visit")

    details = get_EnTaskListMRN(Visit)

    return jsonify({
        "success": True,
        "details": details
    }), 200


# -------------------------------------------------
# Add / Edit Encounter Task
# -------------------------------------------------
@patcoordi_api.route("/tasks/update", methods=["POST"])
@require_scope("dp.task.write")
def addedit_task():

    payload = request.get_json(silent=True) or {}

    data = payload.get("data", {})
    commentData = payload.get("commentData", [])

    Dispo = data.get("disposition")

    details = ""

    if (
        Dispo == "Unable to Assist"
        or Dispo == "Unable to Reach-No SMS"
    ):
        add_comment(data, commentData)
        details = update_ETask(data, commentData)

    elif Dispo in [
        "Scheduling Needed-PCP",
        "Scheduling Needed-Specialist",
        "Scheduling Needed-PCP & Specialist",
        "Scheduling Needed-PCP & 2 Specialist"
    ]:
        add_comment(data, commentData)
        details = Schedule_ETask(data, commentData)

    elif Dispo == "Appointment Scheduled":
        add_comment(data, commentData)
        details = SchAppoimnt_ETask(data, commentData)

    elif (
        Dispo in [
            "Confirmed Attended",
            "Confirmed Did not Show",
            "Confirmed Canceled",
            "Confirmed Canceled and Rescheduled",
            "Unable to Confirm",
            "Scheduling Completed by Other",
            "Unable to schedule-Patient Barrier",
            "Unable to schedule-Office Barrier",
            "Unable to schedule-Payer Barrier",
            "Appointment Not Needed Any more",
            "Office Managed Appointment",
            "Archive Task"
        ]
        or data.get("Tsk") in [
            "OakBend Medical Group SMS",
            "Unable to Assist Reason",
            "Appointment Reminder-PCP",
            "Appointment Reminder-Specialist",
            "Appointment Reminder-PCP & Specialist",
            "Appointment Reminder-PCP & 2 Specialist"
        ]
    ):
        add_comment(data, commentData)
        details = ConfirmApoimnt_ETask(data, commentData)

    return jsonify({
        "success": True,
        "details": details
    }), 200
@patcoordi_api.route(
    "/getpatients",
    methods=["GET"]
)
@require_scope("dp.patcoordi.read")
def get_pat_list():

    details = get_patients()

    return jsonify({
        "success": True,
        "details": details
    })
#