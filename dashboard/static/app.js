const state = { userId: null, period: "today" };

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

document.querySelectorAll(".tabs button").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".tabs button").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    state.period = button.dataset.period;
    refresh();
  });
});
document.querySelector("#refresh").addEventListener("click", refresh);
userSelect.addEventListener("change", () => {
  state.userId = Number(userSelect.value);
  refresh();
});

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
        "Ainda não há métricas neste período. No Mock, abra Semana ou Meses. No Davi, rode o monitor primeiro.";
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

fetch("/api/users")
  .then((response) => response.json())
  .then((users) => {
    users.forEach((user) => {
      const option = document.createElement("option");
      option.value = String(user.id);
      option.textContent = user.display_name;
      userSelect.appendChild(option);
    });
    const mock = users.find((user) => user.slug === "mock") || users[0];
    if (mock) {
      userSelect.value = String(mock.id);
      state.userId = mock.id;
      refresh();
    }
  })
  .catch(() => {
    empty.hidden = false;
    empty.textContent = "Não foi possível falar com o servidor local.";
  });
