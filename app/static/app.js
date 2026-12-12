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

  async function refresh() {
    await api("/api/state");
    if (overviewOpen()) await loadOverview();
  }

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
      $("[data-all-clear]").hidden = true;
      table.hidden = true;
      actions.hidden = true;
      $("[data-jev-read]").hidden = true;
      localOrder = null;
      localOrderCase = null;
      return;
    }
    $("[data-case-sentence]").textContent = c.sentence;
    $("[data-all-clear]").hidden = !state.all_clear;
    $("[data-all-clear]").textContent = state.all_clear || "";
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
    drawJevRead(c, rows);
  }

  function drawJevRead(c, rows) {
    const list = $("[data-jev-read-list]");
    list.replaceChildren();
    rows.forEach((row) => {
      list.appendChild(el("li", null, fill(state.copy.candidate_line, { name: row.name, shifts: row.earlier_shifts_at_cafe, travel: row.travel_minutes, note: row.note })));
    });
    const booked = c.status === "BOOKED" ? c.candidates.find((row) => row.status === "accepted") : null;
    $("[data-why-booked]").hidden = !booked;
    if (booked) {
      $("[data-why-booked]").textContent = fill(state.copy.why_booked, { name: booked.name, rank: booked.rank, count: c.candidates.length, wants_more: booked.wants_more_hours.toFixed(2), fit: booked.fit.toFixed(2) });
    }
    $("[data-jev-read]").hidden = false;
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

  /* Data Model tab. Everything drawn here comes from /api/model: names, fields, positions, relationships. */
  const SVG_NAMESPACE = (() => { const holder = el("div"); holder.innerHTML = "<svg></svg>"; return holder.firstChild.namespaceURI; })();
  const svgEl = (tag, attrs, text) => {
    const node = document.createElementNS(SVG_NAMESPACE, tag);
    Object.entries(attrs || {}).forEach(([key, value]) => node.setAttribute(key, value));
    if (text !== undefined) node.textContent = text;
    return node;
  };
  let model = null;
  let selectedEntity = null;
  const BOX = { width: 200, gapX: 60, gapY: 48, header: 52, line: 16, padding: 10 };

  async function loadModel() {
    if (model) return;
    const response = await fetch("/api/model");
    model = await response.json();
    $("[data-model-info]").textContent = model._info || "";
    drawModel();
    drawModelTable();
  }

  function entityById(id) { return model.entities.find((entity) => entity.id === id); }

  function boxGeometry(entity, height) {
    return {
      x: entity.position.col * (BOX.width + BOX.gapX),
      y: entity.position.row * (height + BOX.gapY),
      width: BOX.width,
      height,
    };
  }

  function edgePoint(box, towards) {
    const cx = box.x + box.width / 2, cy = box.y + box.height / 2;
    const dx = towards.x - cx, dy = towards.y - cy;
    if (dx === 0 && dy === 0) return { x: cx, y: cy };
    const scale = Math.min(box.width / 2 / Math.abs(dx || 1e-9), box.height / 2 / Math.abs(dy || 1e-9));
    return { x: cx + dx * scale, y: cy + dy * scale };
  }

  function drawModel() {
    const maxFields = Math.max(...model.entities.map((entity) => entity.fields.length));
    const height = BOX.header + maxFields * BOX.line + BOX.padding;
    const boxes = {};
    model.entities.forEach((entity) => { boxes[entity.id] = boxGeometry(entity, height); });
    const cols = Math.max(...model.entities.map((entity) => entity.position.col)) + 1;
    const rows = Math.max(...model.entities.map((entity) => entity.position.row)) + 1;
    const svg = svgEl("svg", {
      viewBox: `-1 -1 ${cols * (BOX.width + BOX.gapX) - BOX.gapX + 2} ${rows * (height + BOX.gapY) - BOX.gapY + 2}`,
      role: "img",
    });

    model.relationships.forEach((relationship) => {
      const a = boxes[relationship.from], b = boxes[relationship.to];
      const centerA = { x: a.x + a.width / 2, y: a.y + a.height / 2 };
      const centerB = { x: b.x + b.width / 2, y: b.y + b.height / 2 };
      const start = edgePoint(a, centerB), end = edgePoint(b, centerA);
      const line = svgEl("line", { x1: start.x, y1: start.y, x2: end.x, y2: end.y, class: "relationship" });
      line.dataset.relationship = relationship.id;
      line.dataset.from = relationship.from;
      line.dataset.to = relationship.to;
      svg.appendChild(line);
    });

    model.entities.forEach((entity) => {
      const box = boxes[entity.id];
      const group = svgEl("g", { class: "entity", tabindex: "0", role: "button", transform: `translate(${box.x} ${box.y})` });
      group.dataset.entity = entity.id;
      group.appendChild(svgEl("rect", { width: box.width, height: box.height, class: "entity-box storage-" + entity.storage }));
      group.appendChild(svgEl("text", { x: BOX.padding, y: 22, class: "entity-name" }, entity.name));
      group.appendChild(svgEl("text", { x: box.width - BOX.padding, y: 22, "text-anchor": "end", class: "entity-storage" },
        (state.copy.storage[entity.storage] || entity.storage).toUpperCase()));
      group.appendChild(svgEl("line", { x1: 0, y1: 34, x2: box.width, y2: 34, class: "relationship" }));
      entity.fields.forEach((field, index) => {
        const y = BOX.header + index * BOX.line;
        group.appendChild(svgEl("text", { x: BOX.padding, y }, field.name));
        const key = state.copy.keys[field.key || ""] || "";
        if (key) group.appendChild(svgEl("text", { x: box.width - BOX.padding, y, "text-anchor": "end", class: "entity-key" }, key));
      });
      group.addEventListener("click", () => selectEntity(entity.id));
      group.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") { event.preventDefault(); selectEntity(entity.id); }
      });
      svg.appendChild(group);
    });

    $("[data-model-diagram]").replaceChildren(svg);
  }

  function selectEntity(id) {
    selectedEntity = selectedEntity === id ? null : id;
    const related = new Set();
    $$("[data-model-diagram] .relationship[data-relationship]").forEach((line) => {
      const on = selectedEntity && (line.dataset.from === selectedEntity || line.dataset.to === selectedEntity);
      line.classList.toggle("on", Boolean(on));
      line.classList.toggle("dim", Boolean(selectedEntity && !on));
      if (on) { related.add(line.dataset.from); related.add(line.dataset.to); }
    });
    $$("[data-model-diagram] .entity").forEach((group) => {
      group.classList.toggle("selected", group.dataset.entity === selectedEntity);
      group.classList.toggle("dim", Boolean(selectedEntity && !related.has(group.dataset.entity)));
    });
    drawModelDetails();
  }

  function drawModelDetails() {
    const entity = selectedEntity ? entityById(selectedEntity) : null;
    $("[data-model-hint]").hidden = Boolean(entity);
    $("[data-model-details]").hidden = !entity;
    if (!entity) return;
    $("[data-model-name]").textContent = entity.name;
    $("[data-model-description]").textContent = entity.description || "";
    $("[data-model-source]").textContent = entity.storage === "file"
      ? fill(state.copy.model_source, { source: entity.source, collection: entity.collection })
      : state.copy.model_runtime;
    const fields = $("[data-model-fields]");
    fields.replaceChildren();
    entity.fields.forEach((field) => {
      const tr = el("tr");
      tr.appendChild(el("td", null, field.name));
      tr.appendChild(el("td", null, field.type));
      tr.appendChild(el("td", null, state.copy.keys[field.key || ""] || ""));
      tr.appendChild(el("td", null, field.references || state.copy.no_value));
      fields.appendChild(tr);
    });
    const list = $("[data-model-relationships]");
    list.replaceChildren();
    model.relationships
      .filter((relationship) => relationship.from === entity.id || relationship.to === entity.id)
      .forEach((relationship) => {
        list.appendChild(el("li", null, fill(state.copy.relationship_sentence, {
          from_name: entityById(relationship.from).name,
          label: relationship.label,
          to_name: entityById(relationship.to).name,
          cardinality: relationship.cardinality,
        })));
      });
  }

  function drawModelTable() {
    const body = $("[data-model-table]");
    body.replaceChildren();
    model.relationships.forEach((relationship) => {
      const tr = el("tr");
      [entityById(relationship.from).name, relationship.from_field, entityById(relationship.to).name,
        relationship.cardinality, relationship.label].forEach((value) => tr.appendChild(el("td", null, value)));
      body.appendChild(tr);
    });
  }

  /* Overview tab. Drawn from /api/overview while the tab is open. */
  async function loadOverview() {
    const response = await fetch("/api/overview");
    if (!response.ok) return;
    drawOverview(await response.json());
  }

  function drawOverview(overview) {
    if (!state) return;
    const grid = $("[data-overview]");
    grid.replaceChildren();
    grid.appendChild(el("div", "overview-corner"));
    overview.days.forEach((day) => grid.appendChild(el("div", "overview-day", day.label)));
    overview.cafes.forEach((cafe) => {
      grid.appendChild(el("div", "overview-cafe", cafe.name));
      cafe.cells.forEach((cell) => {
        const box = el("div", "overview-cell");
        const boxes = el("div", "shift-boxes");
        cell.shifts.forEach((shift) => {
          const mark = el("span", "shift-box " + (shift.filled ? "shift-filled" : "shift-vacant"));
          mark.title = state.copy.shift_type[shift.type] || shift.type;
          boxes.appendChild(mark);
        });
        box.appendChild(boxes);
        box.appendChild(el("p", "overview-filled", fill(state.copy.filled_of, { filled: cell.filled, total: cell.total })));
        const riskText = cell.risk === null ? state.copy.no_value : cell.risk.toFixed(2);
        box.appendChild(el("p", "overview-risk", state.copy.sick_risk + " " + riskText));
        const meter = el("div", "meter");
        const inner = el("div", "meter-fill");
        inner.style.width = (cell.risk === null ? 0 : Math.round(cell.risk * 100)) + "%";
        meter.appendChild(inner);
        box.appendChild(meter);
        grid.appendChild(box);
      });
    });
  }

  function overviewOpen() { return !$("[data-panel=overview]").hidden; }

  function drawStory() {
    $$("[data-action=story], [data-action=story-log]").forEach((button) => { button.disabled = state.story.running; });
    const status = state.story.running ? state.story.played + " / " + state.story.total : (state.story.done ? state.copy.story_done : "");
    $$("[data-story-status]").forEach((node) => { node.textContent = status; });
  }

  function render() {
    if (!peopleDrawn) drawPeople();
    drawHeader();
    drawStory();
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

  function startStory(pace) {
    Object.keys(usedLines).forEach((key) => delete usedLines[key]);
    return api("/api/story", { action: "start", pace });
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
      if (button.dataset.tab === "model") loadModel();
      if (button.dataset.tab === "overview") loadOverview();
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
      story: () => startStory("live"),
      "story-log": () => startStory("log"),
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
