"""The chain from a chat message to a booked shift.

Code holds the hard rules (app/rules.py). Jev judges text (app/interpret.py, app/rank.py, and the
reply question here). The store manager decides; after 30 minutes without an answer the system asks
the candidates. A yes is an application: the rule engine checks again before anything is booked.
Every step is logged with a clock time. The reason for the absence is never stored in the case (P4).
"""
import datetime as dt

from app import config, copy, data, interpret, jev, rank, rules

WEEKDAY_LONG = {"Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday", "Thu": "Thursday",
                "Fri": "Friday", "Sat": "Saturday", "Sun": "Sunday"}
OPEN_STATES = ("NEW", "WAITING_FOR_MANAGER", "QUESTIONS_SENT")


class Flow:
    """All runtime state for one demo: the schedule, the cases, the chat and the log."""

    def __init__(self, clock):
        self.clock = clock
        self.schedule = data.load_schedule()
        self.employees = data.load_employees()
        self.cafes = data.load_cafes()
        self.cases = []
        self.chat = []
        self.log = []
        self._next_case = 1
        self._next_offer = 1

    # ----- helpers -------------------------------------------------------------------------------

    def now(self):
        return self.clock.now()

    def name(self, employee_id):
        return self.employees[employee_id]["first_name"]

    def names(self, ids):
        return ", ".join(self.name(e) for e in ids)

    def shift_text(self, shift_id):
        shift = dict(self.schedule["shifts"][shift_id])
        shift["weekday_long"] = WEEKDAY_LONG.get(shift["weekday"], shift["weekday"])
        return copy.shift_text(shift, self.cafes[shift["cafe_id"]]["name"])

    def _log(self, tag, case, key, time=None, **fields):
        entry = {"time": time or self.now(), "tag": copy.LOG_TAGS[tag], "case_id": case["id"] if case else None,
                 "text": copy.LOG[key].format(**fields)}
        for extra in ("probability", "rules", "blocked"):
            if extra in fields:
                entry[extra] = fields[extra]
        self.log.append(entry)
        return entry

    def _say(self, to, text, case=None, time=None):
        self.chat.append({"time": time or self.now(), "from": "system", "to": to, "text": text,
                          "case_id": case["id"] if case else None})

    def open_cases(self):
        return [c for c in self.cases if c["status"] in OPEN_STATES]

    def _offer_for(self, employee_id):
        for case in self.open_cases():
            for offer in case["offers"]:
                if offer["employee_id"] == employee_id and offer["status"] == "sent":
                    return case, offer
        return None, None

    def minutes_to_first_question(self, case):
        if not case.get("first_question_at"):
            return None
        return int((case["first_question_at"] - case["created_at"]).total_seconds() // 60)

    # ----- messages in -----------------------------------------------------------------------------

    def receive_message(self, person_id, text, time=None):
        """A chat message from a person. A reply if they have an open offer, otherwise interpreted."""
        if time is not None:
            self.clock.set(time)
        self.chat.append({"time": self.now(), "from": person_id, "to": None, "text": text, "case_id": None})
        case, offer = self._offer_for(person_id)
        if offer:
            return self._handle_reply(case, offer, text)
        return self._handle_new_message(person_id, text)

    def _handle_new_message(self, person_id, text):
        open_case = self.open_cases()[0] if self.open_cases() else None
        message = {"id": f"chat-{len(self.chat)}", "time": self.now().isoformat(timespec="minutes"),
                   "from_id": person_id, "to_id": None, "channel": "chat", "text": text}
        result = interpret.interpret(message, self.schedule, open_case["shift_id"] if open_case else None)
        shift_part = f", about {self.shift_text(result['shift_id'])}" if result["shift_id"] else ""
        self._log("jev", None, "message_read", name=self.name(person_id), kind=copy.KIND_NAMES[result["type"]],
                  shift_part=shift_part, probability=result["type_probability"])
        if result["type"] in ("absence_urgent", "absence_planned") and result["shift_id"]:
            shift = self.schedule["shifts"][result["shift_id"]]
            if shift["employee_id"] == person_id:
                return self._open_case(message["id"], person_id, result["shift_id"])
        if result["type"] == "unclear_possible_absence":
            return self._notice(person_id, result["shift_id"])
        if open_case and result["offers_to_take"] is not None:
            self._log("jev", open_case, "offer_read", name=self.name(person_id), probability=result["offers_to_take"])
            if result["offers_to_take"] >= config.OFFER_THRESHOLD:
                return self._apply(open_case, person_id)
        self._log("flow", None, "no_case", name=self.name(person_id))
        return None

    def _notice(self, person_id, shift_id):
        manager_id = self._manager_for(person_id, shift_id)
        if shift_id:
            self._say(manager_id, copy.MANAGER_NOTICE.format(name=self.name(person_id), shift=self.shift_text(shift_id)))
        else:
            self._say(manager_id, copy.MANAGER_NOTICE_NO_SHIFT.format(name=self.name(person_id)))
        self._log("flow", None, "notice", name=self.name(person_id))
        return None

    def _manager_for(self, person_id, shift_id):
        if shift_id:
            return self.cafes[self.schedule["shifts"][shift_id]["cafe_id"]]["manager_id"]
        home = self.employees[person_id]["home_area"]
        return next((c["manager_id"] for c in self.cafes.values() if c["district"] == home), "E01")

    # ----- a new case ------------------------------------------------------------------------------

    def _open_case(self, message_id, person_id, shift_id):
        shift = rules.set_vacant(self.schedule, shift_id)
        manager_id = self.cafes[shift["cafe_id"]]["manager_id"]
        now = self.now()
        case = {
            "id": f"C{self._next_case:02d}", "message_id": message_id, "shift_id": shift_id, "manager_id": manager_id,
            "status": "NEW", "created_at": now, "deadline_at": now + dt.timedelta(minutes=config.MANAGER_MINUTES),
            "candidates": [], "order": [], "offers": [], "rule_checks": [],
            "first_question_at": None, "round_sent_at": None, "questions_due_at": None,
        }
        self._next_case += 1
        self.cases.append(case)
        self._log("flow", case, "case_opened", case_id=case["id"], shift=self.shift_text(shift_id))
        self._find_candidates(case)
        case["status"] = "WAITING_FOR_MANAGER"
        self._say(manager_id, copy.MANAGER_PROPOSAL.format(
            shift=self.shift_text(shift_id), names=self.names(case["order"]), deadline=f"{case['deadline_at']:%H:%M}"), case)
        self._log("flow", case, "proposal_sent", manager=self.name(manager_id), deadline=f"{case['deadline_at']:%H:%M}")
        return case

    def _find_candidates(self, case):
        shift = self.schedule["shifts"][case["shift_id"]]
        passing = []
        for employee_id in self.employees:
            if employee_id == shift.get("absent_employee_id"):
                self._log("rules", case, "absent", name=self.name(employee_id))
                continue
            broken = rules.check(self.schedule, employee_id, case["shift_id"])
            case["rule_checks"].append({"employee_id": employee_id, "broken_rules": broken, "booked": False, "checked_at": self.now()})
            if broken:
                self._log("rules", case, "excluded", name=self.name(employee_id), reason=", ".join(broken), rules=broken)
            else:
                passing.append(employee_id)
        self._log("rules", case, "candidates", total=len(self.employees), count=len(passing), names=self.names(passing))
        case["candidates"] = rank.rank(self.schedule, case["shift_id"], passing)
        case["order"] = [c["employee_id"] for c in case["candidates"]]
        ranking = ", ".join(f"{c['rank']}. {self.name(c['employee_id'])} {c['score']:.2f}" for c in case["candidates"])
        self._log("flow", case, "ranked", ranking=ranking)

    # ----- the store manager -------------------------------------------------------------------------

    def manager_approves(self, case):
        self._log("flow", case, "manager_approved", manager=self.name(case["manager_id"]))
        self._first_questions(case, self.now())

    def manager_changes(self, case, order):
        known = [e for e in order if e in case["order"]]
        case["order"] = known + [e for e in case["order"] if e not in known]
        self._log("flow", case, "manager_changed", manager=self.name(case["manager_id"]), names=self.names(case["order"]))
        self._first_questions(case, self.now())

    # ----- the clock -----------------------------------------------------------------------------

    def advance_to(self, moment):
        self.clock.set(moment)
        self.tick()

    def tick(self):
        """Act on everything that fell due. Each action is stamped with the time it fell due."""
        now = self.now()
        for case in self.open_cases():
            if case["status"] == "WAITING_FOR_MANAGER":
                due = case["questions_due_at"] or case["deadline_at"]
                if due <= now:
                    if not case["questions_due_at"]:
                        self._log("flow", case, "deadline_passed", manager=self.name(case["manager_id"]), time=due)
                    self._first_questions(case, due)
            elif case["status"] == "QUESTIONS_SENT":
                reask_at = case["round_sent_at"] + dt.timedelta(minutes=config.REASK_MINUTES)
                if reask_at <= now and any(o["status"] == "sent" for o in case["offers"]):
                    self._ask_remaining(case, reask_at)

    # ----- questions out ---------------------------------------------------------------------------

    def _quiet_until(self, moment):
        """07:00 the same or next day if the moment is in quiet hours, else None."""
        if config.QUIET_END_HOUR <= moment.hour < config.QUIET_START_HOUR:
            return None
        day = moment.date() if moment.hour < config.QUIET_END_HOUR else moment.date() + dt.timedelta(days=1)
        return dt.datetime.combine(day, dt.time(config.QUIET_END_HOUR))

    def _shift_starts_at(self, case):
        shift = self.schedule["shifts"][case["shift_id"]]
        return dt.datetime.fromisoformat(f"{shift['date']}T{shift['start']}")

    def _send_questions(self, case, at, how_many=None):
        quiet_until = self._quiet_until(at)
        if quiet_until:
            if self._shift_starts_at(case) <= quiet_until:
                return self._escalate(case, at)
            if case["questions_due_at"] != quiet_until:
                case["questions_due_at"] = quiet_until
                self._log("flow", case, "quiet_hours", until=f"{quiet_until:%H:%M}", time=at)
            return None
        asked = {o["employee_id"] for o in case["offers"]}
        askable = [e for e in case["order"] if e not in asked and not rank.is_last_resort(e)]
        batch = askable if how_many is None else askable[:how_many]
        if not batch:
            return self._escalate(case, at)
        for employee_id in batch:
            case["offers"].append({"id": f"O{self._next_offer:02d}", "case_id": case["id"], "employee_id": employee_id,
                                   "sent_at": at, "status": "sent"})
            self._next_offer += 1
            self._say(employee_id, copy.QUESTION.format(name=self.name(employee_id), shift=self.shift_text(case["shift_id"])), case, at)
        case["status"] = "QUESTIONS_SENT"
        case["round_sent_at"] = at
        case["questions_due_at"] = None
        if not case["first_question_at"]:
            case["first_question_at"] = at
            self._log("flow", case, "questions_sent", names=self.names(batch), time=at)
        else:
            self._log("flow", case, "reask", names=self.names(batch), time=at)
        return batch

    def _first_questions(self, case, at):
        return self._send_questions(case, at, how_many=config.ASK_AT_ONCE)

    def _ask_remaining(self, case, at):
        return self._send_questions(case, at)

    def _escalate(self, case, at):
        case["status"] = "ESCALATED"
        self._say(case["manager_id"], copy.MANAGER_ESCALATED.format(shift=self.shift_text(case["shift_id"])), case, at)
        self._log("flow", case, "escalated", case_id=case["id"], manager=self.name(case["manager_id"]), time=at)
        return None

    # ----- replies ---------------------------------------------------------------------------------

    def _read_reply(self, case, employee_id, text):
        state = {
            "question_sent": copy.QUESTION.format(name=self.name(employee_id), shift=self.shift_text(case["shift_id"])),
            "reply": text,
            "person": self.name(employee_id),
        }
        questions = {
            "accepts": {
                "type": "noul",
                "instructions": "The person says yes to the shift they were asked about.",
                "criteria": {"true": "They clearly say yes, or that they can or will take the shift.",
                             "false": "Anything else."},
            },
            "declines": {
                "type": "noul",
                "instructions": "The person says no to the shift they were asked about.",
                "criteria": {"true": "They clearly decline, or say they cannot take the shift.",
                             "false": "Anything else."},
            },
        }
        answers = jev.ask_jev(state, questions)
        return answers["accepts"]["noul"], answers["declines"]["noul"]

    def _handle_reply(self, case, offer, text):
        """Two small questions: a clear yes, a clear no. Anything else gets a follow-up."""
        employee_id = offer["employee_id"]
        accepts, declines = self._read_reply(case, employee_id, text)
        if accepts >= config.YES_THRESHOLD:
            self._log("jev", case, "reply_read", name=self.name(employee_id), verdict="yes", probability=accepts)
            return self._apply(case, employee_id, offer)
        if declines >= config.NO_THRESHOLD:
            self._log("jev", case, "reply_read", name=self.name(employee_id), verdict="no", probability=declines)
            offer["status"] = "declined"
            self._say(employee_id, copy.DECLINED.format(name=self.name(employee_id)), case)
            self._log("flow", case, "declined", name=self.name(employee_id))
            if not any(o["status"] == "sent" for o in case["offers"]):
                self._ask_remaining(case, self.now())
            return None
        self._log("jev", case, "reply_read", name=self.name(employee_id), verdict="unclear", probability=max(accepts, declines))
        self._say(employee_id, copy.FOLLOW_UP, case)
        self._log("flow", case, "follow_up", name=self.name(employee_id))
        return None

    # ----- booking ---------------------------------------------------------------------------------

    def _apply(self, case, employee_id, offer=None):
        """A yes is an application. The rule engine checks again at this moment."""
        result = rules.book(self.schedule, employee_id, case["shift_id"])
        case["rule_checks"].append({"employee_id": employee_id, "broken_rules": result["broken_rules"],
                                    "booked": result["booked"], "checked_at": self.now()})
        name = self.name(employee_id)
        if result["booked"]:
            self._log("rules", case, "rules_passed", name=name, rules=[])
            if offer:
                offer["status"] = "accepted"
            self._say(employee_id, copy.BOOKED_WITH_EXCEPTION if "exception" in result else copy.BOOKED, case)
            case["status"] = "BOOKED"
            for other in case["offers"]:
                if other["status"] == "sent":
                    other["status"] = "filled"
                    self._say(other["employee_id"], copy.FILLED.format(name=self.name(other["employee_id"])), case)
            self._say(case["manager_id"], copy.MANAGER_BOOKED.format(name=name, shift=self.shift_text(case["shift_id"])), case)
            self._log("booking", case, "booked", name=name, shift=self.shift_text(case["shift_id"]), manager=self.name(case["manager_id"]))
            return result
        if result.get("reason") == "already_filled":
            if offer:
                offer["status"] = "filled"
            self._say(employee_id, copy.FILLED.format(name=name), case)
            self._log("booking", case, "already_filled", name=name)
            return result
        cafe = self.cafes[self.schedule["shifts"][case["shift_id"]]["cafe_id"]]["name"]
        reason = " ".join(copy.RULE_REASONS[r].format(cafe=cafe) for r in result["broken_rules"])
        if offer:
            offer["status"] = "blocked"
        self._say(employee_id, copy.BLOCKED.format(name=name, reason=reason), case)
        self._log("rules", case, "rules_broken", name=name, rules=result["broken_rules"], broken=", ".join(result["broken_rules"]), blocked=True)
        if offer and not any(o["status"] == "sent" for o in case["offers"]):
            self._ask_remaining(case, self.now())
        return result
