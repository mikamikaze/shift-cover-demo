"""The demo server. One page, a JSON state, and four actions. The state lives in memory.

Start with: python -m app.server
"""
import datetime as dt
import json
import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from app import clock as clock_module
from app import copy, data, flow, jev, risk

DEMO_START = dt.datetime(2026, 12, 12, 8, 10)
DEMO_LINES = json.loads((data.DATA_DIR / "demo_script.json").read_text(encoding="utf-8"))["lines"]
STORY = json.loads((Path(__file__).resolve().parent / "demo_story.json").read_text(encoding="utf-8"))
STATE = {"clock": None, "flow": None, "story": None, "risks": None}


def reset():
    STATE["clock"] = clock_module.Clock(DEMO_START)
    STATE["flow"] = flow.Flow(STATE["clock"])
    STATE["story"] = {"running": False, "next": 0}
    STATE["risks"] = {}


def start_story(pace="live"):
    """Reset, set the clock to the story's start and let it run at the pace. Steps play as the clock passes them."""
    reset()
    STATE["clock"].set(dt.datetime.fromisoformat(STORY["start"]))
    STATE["clock"].set_pace(STORY["paces"][pace])
    STATE["clock"].start()
    STATE["story"]["running"] = True


def play_story():
    """Play every story step whose time the clock has passed, in order. Called before each state is built."""
    story, f, clock = STATE["story"], STATE["flow"], STATE["clock"]
    while story["running"] and story["next"] < len(STORY["steps"]):
        step = STORY["steps"][story["next"]]
        if clock.now() < dt.datetime.fromisoformat(step["at"]):
            return
        story["next"] += 1
        running, at = clock.running, dt.datetime.fromisoformat(step["at"])
        clock.pause()  # the step is stamped with its own time, to the minute, then the clock goes on
        now = clock.now()
        if step["kind"] == "message":
            f.receive_message(step["person"], step["text"], at)
            clock.set(now)
        elif step["kind"] == "approve":
            waiting = [c for c in f.open_cases() if c["status"] == "WAITING_FOR_MANAGER"]
            if waiting:
                clock.set(at)
                f.manager_approves(waiting[0])
                clock.set(now)
        elif step["kind"] == "jump":
            clock.set(dt.datetime.fromisoformat(step["to"]))
        if running:
            clock.start()
    story["running"] = False


def _label(moment):
    return f"{moment:%a %H:%M}"


def _iso(moment):
    return moment.isoformat(timespec="seconds") if moment else None


def _case_json(f, case):
    shift = f.schedule["shifts"][case["shift_id"]]
    booked_by = f.name(shift["employee_id"]) if shift["employee_id"] else ""
    asked = sum(1 for o in case["offers"])
    sentence = copy.CASE_SENTENCE[case["status"]].format(
        shift=f.shift_text(case["shift_id"]), deadline=f"{case['deadline_at']:%H:%M}", count=asked, name=booked_by)
    offer_status = {o["employee_id"]: o["status"] for o in case["offers"]}
    return {
        "id": case["id"], "status": case["status"], "shift_id": case["shift_id"], "shift": f.shift_text(case["shift_id"]),
        "manager_id": case["manager_id"], "sentence": sentence,
        "created_at": _iso(case["created_at"]), "deadline_at": _iso(case["deadline_at"]),
        "deadline_label": f"{case['deadline_at']:%H:%M}",
        "questions_due_at": _iso(case["questions_due_at"]),
        "first_question_at": _iso(case["first_question_at"]),
        "first_question_label": f"{case['first_question_at']:%H:%M}" if case["first_question_at"] else None,
        "order": case["order"],
        "candidates": [{"rank": c["rank"], "employee_id": c["employee_id"], "name": f.name(c["employee_id"]),
                        "score": round(c["score"], 2), "wants_more_hours": round(c["wants_more_hours"], 2),
                        "fit": round(c["fit"], 2), "last_resort": c["last_resort"],
                        "note": c["note"], "earlier_shifts_at_cafe": c["earlier_shifts_at_cafe"],
                        "travel_minutes": c["travel_minutes"],
                        "status": offer_status.get(c["employee_id"], "")} for c in case["candidates"]],
        "offers": [{"id": o["id"], "employee_id": o["employee_id"], "name": f.name(o["employee_id"]),
                    "sent_at": _iso(o["sent_at"]), "status": o["status"]} for o in case["offers"]],
        "metric": f.minutes_to_first_question(case),
        "booked_by": booked_by,
    }


def _all_clear(f, current):
    """The closing sentence when the current case is booked and no case is open. Otherwise None."""
    if not current or current["status"] != "BOOKED" or f.open_cases():
        return None
    return copy.ALL_CLEAR.format(name=current["booked_by"], shift=current["shift"])


def overview_json():
    """Three days from the clock's day, per cafe: filled shifts from the live schedule and Jev's sick risk."""
    f, clock = STATE["flow"], STATE["clock"]
    play_story()
    f.tick()
    days = [clock.now().date() + dt.timedelta(days=i) for i in range(3)]
    cafes = []
    for cafe_id, cafe in f.cafes.items():
        cells = []
        for day in days:
            date = day.isoformat()
            shifts = risk.roster(f.schedule, cafe_id, date)
            cells.append({"date": date, "filled": sum(1 for s in shifts if s["employee_id"]), "total": len(shifts),
                          "shifts": [{"id": s["shift_id"], "type": s["shift_type"], "filled": bool(s["employee_id"])} for s in shifts],
                          "risk": _sick_risk(f, cafe_id, date)})
        cafes.append({"id": cafe_id, "name": cafe["name"], "cells": cells})
    return {"days": [{"date": d.isoformat(), "label": f"{d:%a %d %b}"} for d in days], "cafes": cafes}


def _sick_risk(f, cafe_id, date):
    """Jev's risk for the roster as it is now. The first time a roster is read, a Jev row goes in the log."""
    state, _ = risk.build_request(f.schedule, cafe_id, date)
    key = json.dumps(state, sort_keys=True)
    if key not in STATE["risks"]:
        value = risk.sick_risk(f.schedule, cafe_id, date)
        if value is None:
            return None
        STATE["risks"][key] = value
        day = dt.date.fromisoformat(date)
        f.log.append({"time": f.now(), "tag": copy.LOG_TAGS["jev"], "case_id": None, "probability": value,
                      "text": copy.LOG["sick_risk"].format(cafe=f.cafes[cafe_id]["name"], day=f"{day:%a %d %b}")})
    return STATE["risks"][key]


def state_json():
    f, clock = STATE["flow"], STATE["clock"]
    play_story()
    f.tick()
    now = clock.now()
    cases = [_case_json(f, c) for c in f.cases]
    current = cases[-1] if cases else None
    return {
        "clock": {"now": _iso(now), "label": _label(now), "running": clock.running, "pace": clock.pace},
        "story": {"running": STATE["story"]["running"], "done": STATE["story"]["next"] >= len(STORY["steps"]),
                  "played": STATE["story"]["next"], "total": len(STORY["steps"])},
        "metric": current["metric"] if current else None,
        "all_clear": _all_clear(f, current),
        "chat": [{"time": _iso(m["time"]), "time_label": _label(m["time"]), "from_id": m["from"],
                  "from_name": copy.UI["system"] if m["from"] == "system" else f.name(m["from"]),
                  "to_id": m["to"], "to_name": f.name(m["to"]) if m["to"] else None,
                  "system": m["from"] == "system", "text": m["text"], "case_id": m["case_id"]} for m in f.chat],
        "case": current,
        "cases": cases,
        "log": [{"time": _iso(e["time"]), "time_label": _label(e["time"]), "tag": e["tag"], "text": e["text"],
                 "case_id": e["case_id"], "probability": e.get("probability"), "rules": e.get("rules"),
                 "blocked": bool(e.get("blocked"))} for e in f.log],
        "people": [{"id": e["id"], "name": e["first_name"], "role": e["role"].replace("_", " ")} for e in f.employees.values()],
        "demo_lines": [{"employee_id": l["employee_id"], "text": l["text"]} for l in DEMO_LINES],
        "copy": copy.UI,
    }


def create_app():
    app = Flask(__name__)
    if STATE["flow"] is None:
        reset()

    @app.get("/")
    def index():
        return render_template("index.html", copy=copy, rules=list(data.load_rules().values()))

    @app.get("/api/state")
    def api_state():
        return jsonify(state_json())

    @app.get("/api/overview")
    def api_overview():
        return jsonify(overview_json())

    @app.post("/api/message")
    def api_message():
        body = request.get_json(force=True)
        person_id, text = body.get("person_id"), (body.get("text") or "").strip()
        if person_id not in STATE["flow"].employees or not text:
            return jsonify({"error": "person_id and text are required"}), 400
        try:
            STATE["flow"].receive_message(person_id, text)
        except jev.JevError as exc:
            STATE["flow"].log.append({"time": STATE["clock"].now(), "tag": copy.LOG_TAGS["jev"], "case_id": None,
                                      "text": copy.LOG["jev_error"].format(detail=exc), "blocked": True})
        return jsonify(state_json())

    @app.post("/api/manager")
    def api_manager():
        body = request.get_json(force=True)
        f = STATE["flow"]
        waiting = [c for c in f.open_cases() if c["status"] == "WAITING_FOR_MANAGER"]
        if not waiting:
            return jsonify({"error": "no case is waiting for the store manager"}), 400
        if body.get("action") == "approve":
            f.manager_approves(waiting[0])
        elif body.get("action") == "change":
            f.manager_changes(waiting[0], body.get("order") or [])
        else:
            return jsonify({"error": "action must be approve or change"}), 400
        return jsonify(state_json())

    @app.post("/api/clock")
    def api_clock():
        body = request.get_json(force=True)
        action, clock = body.get("action"), STATE["clock"]
        if action == "start":
            clock.start()
        elif action == "pause":
            clock.pause()
        elif action == "step":
            clock.step(int(body.get("minutes", 1)))
        elif action == "set":
            clock.set(dt.datetime.fromisoformat(body["time"]))
        else:
            return jsonify({"error": "action must be start, pause, step or set"}), 400
        return jsonify(state_json())

    @app.post("/api/story")
    def api_story():
        body = request.get_json(force=True)
        action, pace = body.get("action"), body.get("pace", "live")
        if action == "start" and pace in STORY["paces"]:
            start_story(pace)
        elif action == "stop":
            STATE["story"]["running"] = False
            STATE["clock"].set_pace(clock_module.DEFAULT_PACE)
        else:
            return jsonify({"error": "action must be start or stop, pace live or log"}), 400
        return jsonify(state_json())

    @app.post("/api/reset")
    def api_reset():
        reset()
        return jsonify(state_json())

    @app.get("/api/model")
    def api_model():
        """The data model as it is in the file. MODEL_PATH overrides the default, read at each request."""
        path = os.environ.get("MODEL_PATH") or str(data.DATA_DIR / "model.json")
        return jsonify(json.loads(open(path, encoding="utf-8").read()))

    return app


if __name__ == "__main__":
    offline = os.environ.get("DEMO_OFFLINE") == "1"
    print(f"Shift Cover on http://127.0.0.1:5000 ({'offline, saved answers only' if offline else 'online'})")
    create_app().run(host="127.0.0.1", port=5000, debug=False)
