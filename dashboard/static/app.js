const state = { userId: null, period: "today", users: [], monitorRunning: false, userPanelMode: "create" };

const userSelect = document.querySelector("#user");
const game = document.querySelector("#game");
const empty = document.querySelector("#empty");
const content = document.querySelector("#content");
const cards = document.querySelector("#cards");
const anomalies = document.querySelector("#anomalies");
const distribution = document.querySelector("#distribution");
const distTitle = document.querySelector("#dist-title");
const trend = document.querySelector("#trend");
const alertsBody = document.querySelector("#alerts");
const cameraStatus = document.querySelector("#camera-status");
const cameraStart = document.querySelector("#camera-start");
const cameraStop = document.querySelector("#camera-stop");
const userPanel = document.querySelector("#user-panel");
const userName = document.querySelector("#user-name");
const userPanelTitle = document.querySelector("#user-panel-title");
const userPanelError = document.querySelector("#user-panel-error");
const cameraPanel = document.querySelector("#camera-panel");
const cameraNotify = document.querySelector("#camera-notify");
const cameraUserLabel = document.querySelector("#camera-user-label");
const cameraPanelError = document.querySelector("#camera-panel-error");

document.querySelectorAll(".tabs button").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".tabs button").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    state.period = button.dataset.period;
    refresh();
  });
});
document.querySelector("#refresh").addEventListener("click", () => {
  refresh();
  refreshMonitorStatus();
});
userSelect.addEventListener("change", () => {
  state.userId = Number(userSelect.value);
  refresh();
});

document.querySelector("#user-new").addEventListener("click", () => openUserPanel("create"));
document.querySelector("#user-rename").addEventListener("click", () => openUserPanel("rename"));
document.querySelector("#user-delete").addEventListener("click", deleteSelectedUser);
document.querySelector("#user-cancel").addEventListener("click", closeUserPanel);
document.querySelector("#user-save").addEventListener("click", submitUserPanel);

cameraStart.addEventListener("click", openCameraPanel);
cameraStop.addEventListener("click", stopCamera);
document.querySelector("#camera-cancel").addEventListener("click", closeCameraPanel);
document.querySelector("#camera-confirm").addEventListener("click", startCamera);

function query(path) {
  const params = new URLSearchParams({ user_id: String(state.userId), period: state.period });
  return fetch(`${path}?${params}`).then((response) => {
    if (!response.ok) throw new Error("Falha ao ler a API");
    return response.json();
  });
}

function minutes(seconds) {
  const value = Number(seconds) / 60;
  if (value < 60) return `${Math.round(value)} min`;
  return `${(value / 60).toFixed(1)} h`;
}

function bars(target, points, bad) {
  target.replaceChildren();
  if (!points.length) {
    target.textContent = "Sem dados neste recorte.";
    return;
  }
  const max = Math.max(...points.map((point) => point.value), 1);
  points.forEach((point) => {
    const row = document.createElement("div");
    row.className = bad ? "bar-row bad" : "bar-row";
    const name = document.createElement("span");
    name.textContent = point.label;
    const track = document.createElement("div");
    track.className = "track";
    const fill = document.createElement("div");
    fill.className = "fill";
    fill.style.width = `${Math.max(2, (point.value / max) * 100)}%`;
    track.appendChild(fill);
    const value = document.createElement("span");
    value.textContent = point.suffix ? `${point.value}${point.suffix}` : String(point.value);
    row.append(name, track, value);
    target.appendChild(row);
  });
}

function renderGame(payload) {
  game.hidden = false;
  game.replaceChildren();
  const bits = [
    ["Score de hoje", payload.score === null ? "—" : String(payload.score)],
    ["Sequência", `${payload.streak} dias`],
    ["Meta de hoje", payload.meta_atingida ? "atingida" : "ainda não"],
    ["Boa postura hoje", payload.good_posture_pct_today === null ? "—" : `${payload.good_posture_pct_today}%`],
  ];
  bits.forEach(([label, value]) => {
    const block = document.createElement("div");
    const strong = document.createElement("strong");
    strong.textContent = value;
    const span = document.createElement("span");
    span.textContent = label;
    block.append(strong, span);
    game.appendChild(block);
  });
  const badges = document.createElement("div");
  const title = document.createElement("span");
  title.textContent = "Badges";
  const strong = document.createElement("strong");
  strong.textContent = payload.badges.length
    ? payload.badges.map((badge) => badge.label).join(", ")
    : "nenhum ainda";
  badges.append(strong, title);
  game.appendChild(badges);
}

function renderSummary(payload) {
  const items = [
    ["Tempo monitorado", minutes(payload.seconds_monitored)],
    ["Boa postura", `${payload.good_posture_pct}%`],
    ["Score do período", payload.score === null ? "—" : String(payload.score)],
    ["Alertas", `${payload.alerts_count} · média ${payload.alerts_avg_duration_s}s`],
    ["Pose válida", `${payload.pose_quality_pct}%`],
  ];
  cards.replaceChildren();
  items.forEach(([label, value]) => {
    const card = document.createElement("article");
    const span = document.createElement("span");
    span.textContent = label;
    const strong = document.createElement("strong");
    strong.textContent = value;
    card.append(span, strong);
    cards.appendChild(card);
  });
}

function renderAlerts(rows) {
  alertsBody.replaceChildren();
  if (!rows.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 3;
    td.textContent = "Nenhum alerta neste período.";
    tr.appendChild(td);
    alertsBody.appendChild(tr);
    return;
  }
  rows.forEach((row) => {
    const tr = document.createElement("tr");
    [row.started_at.replace("T", " "), row.label, row.duration_s === null ? "—" : `${row.duration_s}s`].forEach((text) => {
      const td = document.createElement("td");
      td.textContent = text;
      tr.appendChild(td);
    });
    alertsBody.appendChild(tr);
  });
}

function selectedUser() {
  return state.users.find((user) => user.id === state.userId) || null;
}

function fillUsers(users, preferId) {
  state.users = users;
  userSelect.replaceChildren();
  users.forEach((user) => {
    const option = document.createElement("option");
    option.value = String(user.id);
    option.textContent = user.display_name;
    userSelect.appendChild(option);
  });
  const preferred = users.find((user) => user.id === preferId)
    || users.find((user) => user.slug === "mock")
    || users[0];
  if (!preferred) {
    state.userId = null;
    return;
  }
  userSelect.value = String(preferred.id);
  state.userId = preferred.id;
}

async function loadUsers(preferId) {
  const response = await fetch("/api/users");
  if (!response.ok) throw new Error("Falha ao ler usuários");
  const users = await response.json();
  fillUsers(users, preferId);
}

function showPanelError(el, message) {
  el.hidden = !message;
  el.textContent = message || "";
}

function openUserPanel(mode) {
  state.userPanelMode = mode;
  showPanelError(userPanelError, "");
  cameraPanel.hidden = true;
  if (mode === "create") {
    userPanelTitle.textContent = "Novo usuário";
    userName.value = "";
  } else {
    const user = selectedUser();
    if (!user) return;
    userPanelTitle.textContent = "Renomear usuário";
    userName.value = user.display_name;
  }
  userPanel.hidden = false;
  userName.focus();
}

function closeUserPanel() {
  userPanel.hidden = true;
  showPanelError(userPanelError, "");
}

async function submitUserPanel() {
  const name = userName.value.trim();
  if (!name) {
    showPanelError(userPanelError, "Informe um nome.");
    return;
  }
  try {
    if (state.userPanelMode === "create") {
      const response = await fetch("/api/users", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ display_name: name }),
      });
      if (!response.ok) {
        const detail = await response.json().catch(() => ({}));
        throw new Error(detail.detail || "Não foi possível criar o usuário.");
      }
      const created = await response.json();
      await loadUsers(created.id);
    } else {
      const response = await fetch(`/api/users/${state.userId}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ display_name: name }),
      });
      if (!response.ok) {
        const detail = await response.json().catch(() => ({}));
        throw new Error(detail.detail || "Não foi possível renomear.");
      }
      await loadUsers(state.userId);
    }
    closeUserPanel();
    refresh();
  } catch (error) {
    showPanelError(userPanelError, error.message);
  }
}

async function deleteSelectedUser() {
  const user = selectedUser();
  if (!user) return;
  if (!window.confirm(`Excluir "${user.display_name}" e todo o histórico dele?`)) return;
  const response = await fetch(`/api/users/${user.id}`, { method: "DELETE" });
  if (!response.ok && response.status !== 204) {
    const detail = await response.json().catch(() => ({}));
    window.alert(detail.detail || "Não foi possível excluir o usuário.");
    return;
  }
  await loadUsers();
  if (state.userId) refresh();
  else {
    content.hidden = true;
    game.hidden = true;
    empty.hidden = false;
    empty.textContent = "Cadastre um usuário para começar.";
  }
}

function setMonitorUi(running) {
  state.monitorRunning = running;
  cameraStatus.textContent = running ? "Câmera em execução" : "Câmera parada";
  cameraStart.disabled = running;
  cameraStop.disabled = !running;
}

async function refreshMonitorStatus() {
  try {
    const response = await fetch("/api/monitor/status");
    if (!response.ok) return;
    const payload = await response.json();
    setMonitorUi(Boolean(payload.running));
  } catch (_error) {
    // status é informativo
  }
}

function openCameraPanel() {
  const user = selectedUser();
  if (!user) {
    window.alert("Escolha um usuário no select.");
    return;
  }
  userPanel.hidden = true;
  cameraUserLabel.textContent = `Usuário: ${user.display_name}`;
  cameraNotify.checked = false;
  showPanelError(cameraPanelError, "");
  cameraPanel.hidden = false;
}

function closeCameraPanel() {
  cameraPanel.hidden = true;
  showPanelError(cameraPanelError, "");
}

async function startCamera() {
  const user = selectedUser();
  if (!user) return;
  showPanelError(cameraPanelError, "");
  const response = await fetch("/api/monitor/start", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id: user.id, notify: cameraNotify.checked }),
  });
  if (response.status === 409) {
    showPanelError(cameraPanelError, "A câmera já está em execução.");
    setMonitorUi(true);
    return;
  }
  if (!response.ok) {
    const detail = await response.json().catch(() => ({}));
    showPanelError(cameraPanelError, detail.detail || "Não foi possível iniciar a câmera.");
    return;
  }
  setMonitorUi(true);
  closeCameraPanel();
}

async function stopCamera() {
  const response = await fetch("/api/monitor/stop", { method: "POST" });
  if (!response.ok) {
    window.alert("Não foi possível parar a câmera.");
    return;
  }
  const payload = await response.json();
  setMonitorUi(Boolean(payload.running));
}

async function refresh() {
  if (!state.userId) return;
  try {
    const [sum, dist, trendPayload, alertRows, gamePayload] = await Promise.all([
      query("/api/summary"),
      query("/api/distribution"),
      query("/api/trend"),
      query("/api/alerts"),
      fetch(`/api/gamification?user_id=${state.userId}`).then((response) => {
        if (!response.ok) throw new Error("Falha ao ler a API");
        return response.json();
      }),
    ]);
    renderGame(gamePayload);
    if (!sum.has_data) {
      empty.hidden = false;
      empty.textContent =
        "Ainda não há métricas neste período. No Mock, abra Semana ou Meses. Em um usuário real, inicie a câmera primeiro.";
      content.hidden = true;
      return;
    }
    empty.hidden = true;
    content.hidden = false;
    renderSummary(sum);
    bars(anomalies, [
      { label: "Lateral", value: Math.round(sum.seconds_bad_head_lateral / 60), suffix: " min" },
      { label: "À frente", value: Math.round(sum.seconds_bad_forward_lean / 60), suffix: " min" },
      { label: "Assimetria", value: Math.round(sum.seconds_bad_shoulder_asymmetry / 60), suffix: " min" },
      { label: "Ombros elev.", value: Math.round(sum.seconds_bad_shoulder_elevation / 60), suffix: " min" },
      { label: "Proximidade", value: Math.round(sum.seconds_bad_proximity / 60), suffix: " min" },
    ], true);
    distTitle.textContent = dist.kind === "week" ? "Por semana" : "Por hora do dia";
    bars(distribution, dist.points.map((point) => ({ ...point, suffix: "%" })));
    if (trendPayload.mode === "compare") {
      const today = trendPayload.today_pct === null ? "sem dado hoje" : `${trendPayload.today_pct}% hoje`;
      const week = trendPayload.week_avg_pct === null ? "sem média da semana" : `${trendPayload.week_avg_pct}% na semana`;
      trend.textContent = `${today} · ${week}`;
    } else {
      bars(trend, trendPayload.points.map((point) => ({ ...point, suffix: "%" })));
    }
    renderAlerts(alertRows);
  } catch (error) {
    content.hidden = true;
    empty.hidden = false;
    empty.textContent =
      "Não foi possível carregar as métricas. Rode ./down e ./up de novo para reiniciar a dashboard.";
    console.error(error);
  }
}

loadUsers()
  .then(() => {
    if (state.userId) refresh();
    refreshMonitorStatus();
    setInterval(refreshMonitorStatus, 4000);
  })
  .catch(() => {
    empty.hidden = false;
    empty.textContent = "Não foi possível falar com o servidor local.";
  });
