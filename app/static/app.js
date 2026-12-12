/* Shift Cover demo. Plain JavaScript: fetch the state once a second and draw it. No product text lives here. */
(function () {
  "use strict";

  const $ = (selector, root) => (root || document).querySelector(selector);
  const $$ = (selector, root) => Array.from((root || document).querySelectorAll(selector));
  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  };
  const fill = (template, values) => template.replace(/\{(\w+)\}/g, (_, key) => values[key]);

  let state = null;
  let peopleDrawn = false;
  let localOrder = null;
  let localOrderCase = null;
  const usedLines = {};

  async function api(path, body) {
    const response = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : undefined);
    const json = await response.json();
    if (response.ok && json.clock) { state = json; render(); }
    return json;
  }

  function refresh() { return api("/api/state"); }

  function drawPeople() {
    const select = $("[data-person]");
    state.people.forEach((person) => {
      const option = el("option", null, person.name + ", " + person.role);
      option.value = person.id;
      select.appendChild(option);
    });
    peopleDrawn = true;
  }

  function drawHeader() {
    $("[data-clock]").textContent = state.clock.label;
    $("[data-metric]").textContent = state.metric === null ? state.copy.no_value : String(state.metric);
    $("[data-action=start]").disabled = state.clock.running;
    $("[data-action=pause]").disabled = !state.clock.running;
  }

  function drawChat() {
    const list = $("[data-chat]");
    list.replaceChildren();
    if (!state.chat.length) { list.appendChild(el("p", "empty", state.copy.chat_empty)); return; }
    state.chat.forEach((message) => {
      const item = el("article", "chat-item" + (message.system ? " chat-item-system" : ""));
      const meta = el("div", "chat-meta");
      const who = message.system ? message.from_name + " " + state.copy.to + " " + message.to_name : message.from_name;
      meta.appendChild(el("span", null, who));
      meta.appendChild(el("span", null, message.time_label));
      item.appendChild(meta);
      item.appendChild(el("p", "chat-text", message.text));
      list.appendChild(item);
    });
    list.scrollTop = list.scrollHeight;
  }

  function minutesLeft(iso) {
    const diff = (new Date(iso) - new Date(state.clock.now)) / 60000;
    return Math.max(0, Math.ceil(diff));
  }

  function drawManager() {
    const c = state.case;
    const table = $("[data-candidates]");
    const actions = $("[data-manager-actions]");
    const countdown = $("[data-countdown]");
    if (!c) {
      $("[data-case-sentence]").textContent = $("[data-case-sentence]").dataset.empty;
      countdown.textContent = "";
      table.hidden = true;
      actions.hidden = true;
      localOrder = null;
      localOrderCase = null;
      return;
    }
    $("[data-case-sentence]").textContent = c.sentence;
    const waiting = c.status === "WAITING_FOR_MANAGER";
    actions.hidden = !waiting;
    if (waiting) {
      const due = c.questions_due_at || c.deadline_at;
      const left = minutesLeft(due);
      countdown.textContent = left > 0 ? fill(state.copy.countdown, { minutes: left }) : state.copy.countdown_now;
    } else if (c.first_question_label) {
      countdown.textContent = fill(state.copy.questions_sent_at, { time: c.first_question_label });
    } else {
      countdown.textContent = "";
    }
    if (!localOrder || localOrderCase !== c.id || !waiting) { localOrder = c.order.slice(); localOrderCase = c.id; }
    const byId = Object.fromEntries(c.candidates.map((row) => [row.employee_id, row]));
    const rows = (waiting ? localOrder : c.order).map((id) => byId[id]).filter(Boolean);
    const body = $("tbody", table);
    body.replaceChildren();
    rows.forEach((row, index) => {
      const tr = el("tr");
      tr.appendChild(el("td", "numeric", String(index + 1)));
      tr.appendChild(el("td", "nowrap", row.name));
      tr.appendChild(el("td", "numeric", row.score.toFixed(2)));
      tr.appendChild(el("td", "numeric", row.wants_more_hours.toFixed(2)));
      tr.appendChild(el("td", "numeric", row.fit.toFixed(2)));
      tr.appendChild(el("td", "muted", state.copy.offer_status[row.status] || ""));
      const cell = el("td");
      if (waiting && index > 0) {
        const up = el("button", "button button-ghost button-sm", state.copy.move_up);
        up.type = "button";
        up.addEventListener("click", () => {
          [localOrder[index - 1], localOrder[index]] = [localOrder[index], localOrder[index - 1]];
          drawManager();
        });
        cell.appendChild(up);
      }
      tr.appendChild(cell);
      body.appendChild(tr);
    });
    table.hidden = false;
  }

  function drawLog() {
    const body = $("tbody", $("[data-log]"));
    body.replaceChildren();
    $("[data-log-empty]").hidden = state.log.length > 0;
    $("[data-log]").hidden = state.log.length === 0;
    state.log.forEach((entry) => {
      const tr = el("tr", entry.blocked ? "blocked" : "");
      tr.appendChild(el("td", "time", entry.time_label));
      const tag = el("td");
      tag.appendChild(el("span", "badge source-" + entry.tag.toLowerCase(), state.copy.sources[entry.tag] || entry.tag));
      tr.appendChild(tag);
      tr.appendChild(el("td", "event source-" + entry.tag.toLowerCase(), entry.text));
      let detail = "";
      if (entry.probability !== null && entry.probability !== undefined) detail = fill(state.copy.probability, { value: entry.probability.toFixed(2) });
      else if (entry.rules && entry.rules.length) detail = entry.rules.join(", ");
      tr.appendChild(el("td", "detail", detail));
      body.appendChild(tr);
    });
    const wrap = $(".log-wrap");
    wrap.scrollTop = wrap.scrollHeight;
  }

  function render() {
    if (!peopleDrawn) drawPeople();
    drawHeader();
    drawChat();
    drawManager();
    drawLog();
  }

  function insertExample() {
    const person = $("[data-person]").value;
    const lines = state.demo_lines.filter((line) => line.employee_id === person);
    if (!lines.length) return;
    const index = Math.min(usedLines[person] || 0, lines.length - 1);
    $("[data-text]").value = lines[index].text;
    usedLines[person] = index + 1;
  }

  async function send() {
    const text = $("[data-text]").value.trim();
    if (!text) return;
    $("[data-text]").value = "";
    await api("/api/message", { person_id: $("[data-person]").value, text });
  }

  function toggleSwitch(button) {
    const on = button.getAttribute("aria-checked") !== "true";
    button.setAttribute("aria-checked", String(on));
    if (button.dataset.switch === "theme") document.documentElement.setAttribute("data-theme", on ? "dark" : "light");
    if (button.dataset.switch === "presentation") document.documentElement.setAttribute("data-presentation", on ? "on" : "off");
  }

  document.addEventListener("click", (event) => {
    const button = event.target.closest("[data-action], [data-switch], [data-tab]");
    if (!button) return;
    if (button.dataset.switch) return toggleSwitch(button);
    if (button.dataset.tab) {
      $$("[data-tab]").forEach((tab) => tab.setAttribute("aria-selected", String(tab === button)));
      $$("[data-panel]").forEach((panel) => { panel.hidden = panel.dataset.panel !== button.dataset.tab; });
      return;
    }
    const actions = {
      send,
      insert: insertExample,
      approve: () => api("/api/manager", { action: "approve" }),
      change: () => api("/api/manager", { action: "change", order: localOrder || [] }),
      start: () => api("/api/clock", { action: "start" }),
      pause: () => api("/api/clock", { action: "pause" }),
      reset: () => { Object.keys(usedLines).forEach((key) => delete usedLines[key]); return api("/api/reset", {}); },
    };
    if (actions[button.dataset.action]) actions[button.dataset.action]();
  });

  $("[data-text]").addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); send(); }
  });

  $("[data-case-sentence]").dataset.empty = $("[data-case-sentence]").textContent;
  refresh();
  setInterval(refresh, 1000);
})();
