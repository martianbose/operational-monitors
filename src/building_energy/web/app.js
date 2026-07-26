const state = { buildings: [], selected: null };
const $ = (selector) => document.querySelector(selector);
const ui = {
  buildingCount: $("#building-count"), energyTotal: $("#energy-total"), costTotal: $("#cost-total"),
  anomalyTotal: $("#anomaly-total"), table: $("#building-table"), updated: $("#updated"),
  title: $("#detail-title"), badge: $("#detail-badge"), facts: document.querySelectorAll(".facts strong"),
  canvas: $("#load-chart"), empty: $("#chart-empty"), dialog: $("#reading-dialog"),
  form: $("#reading-form"), formStatus: $("#form-status"), scenarioStatus: $("#scenario-status")
};

async function api(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed (${response.status})`);
  }
  return response.json();
}

async function load(preferred = state.selected) {
  ui.updated.textContent = "Refreshing…";
  try {
    const { buildings } = await api("/buildings");
    state.buildings = await Promise.all(buildings.map(async (id) => {
      const [readings, summary] = await Promise.all([
        api(`/buildings/${encodeURIComponent(id)}/readings`),
        api(`/buildings/${encodeURIComponent(id)}/summary`)
      ]);
      return { id, readings, summary };
    }));
    renderMetrics();
    renderTable();
    ui.updated.textContent = `Updated ${new Date().toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"})}`;
    if (state.buildings.length) {
      const target = state.buildings.find((item) => item.id === preferred) || state.buildings[state.buildings.length - 1];
      select(target.id);
    } else clearDetail();
  } catch (error) {
    ui.table.innerHTML = `<tr><td colspan="4" class="empty">${escapeHtml(error.message)}</td></tr>`;
    ui.updated.textContent = "Unable to refresh";
  }
}

function renderMetrics() {
  const energy = state.buildings.reduce((sum, item) => sum + item.summary.total_energy_kwh, 0);
  const cost = state.buildings.reduce((sum, item) => sum + item.summary.estimated_cost, 0);
  const anomalies = state.buildings.reduce((sum, item) => sum + item.summary.anomaly_count, 0);
  ui.buildingCount.textContent = state.buildings.length;
  ui.energyTotal.textContent = compact(energy);
  ui.costTotal.textContent = `RM ${compact(cost)}`;
  ui.anomalyTotal.textContent = anomalies;
}

function renderTable() {
  if (!state.buildings.length) {
    ui.table.innerHTML = '<tr><td colspan="4" class="empty">No meter data yet. Generate a scenario or add a reading.</td></tr>';
    return;
  }
  ui.table.innerHTML = state.buildings.map(({id, summary}) => `
    <tr data-id="${escapeHtml(id)}" tabindex="0">
      <td>${escapeHtml(id)}</td>
      <td>${summary.total_energy_kwh.toFixed(1)} kWh</td>
      <td>${summary.peak_demand_kw.toFixed(1)} kW</td>
      <td><span class="badge ${summary.anomaly_count ? "risk" : "good"}">${summary.anomaly_count ? `${summary.anomaly_count} alerts` : "Efficient"}</span></td>
    </tr>`).join("");
  ui.table.querySelectorAll("tr[data-id]").forEach((row) => {
    row.addEventListener("click", () => select(row.dataset.id));
    row.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") select(row.dataset.id);
    });
  });
}

function select(id) {
  const item = state.buildings.find((building) => building.id === id);
  if (!item) return;
  state.selected = id;
  document.querySelectorAll("tr[data-id]").forEach((row) => row.classList.toggle("selected", row.dataset.id === id));
  ui.title.textContent = id;
  ui.badge.textContent = item.summary.anomaly_count ? "Review needed" : "Efficient";
  ui.badge.className = `badge ${item.summary.anomaly_count ? "risk" : "good"}`;
  const values = [
    `${item.summary.total_energy_kwh.toFixed(1)} kWh`,
    `${item.summary.peak_demand_kw.toFixed(1)} kW`,
    `RM ${item.summary.estimated_cost.toFixed(2)}`,
    item.summary.anomaly_count
  ];
  ui.facts.forEach((node, index) => node.textContent = values[index]);
  draw(item.readings);
}

function clearDetail() {
  ui.title.textContent = "No buildings recorded";
  ui.badge.textContent = "Awaiting data";
  ui.badge.className = "badge neutral";
  ui.empty.hidden = false;
}

function draw(readings) {
  const canvas = ui.canvas;
  const rect = canvas.getBoundingClientRect();
  const ratio = window.devicePixelRatio || 1;
  canvas.width = rect.width * ratio;
  canvas.height = rect.height * ratio;
  const ctx = canvas.getContext("2d");
  ctx.scale(ratio, ratio);
  const pad = {top: 22, right: 22, bottom: 27, left: 40};
  const w = rect.width - pad.left - pad.right;
  const h = rect.height - pad.top - pad.bottom;
  const values = readings.map((item) => item.demand_kw);
  const max = Math.max(150, ...values) * 1.08;
  const x = (index) => pad.left + (index / Math.max(1, readings.length - 1)) * w;
  const y = (value) => pad.top + (1 - value / max) * h;

  ctx.font = "10px system-ui";
  ctx.fillStyle = "#687871";
  [45, 120].forEach((limit) => {
    ctx.strokeStyle = limit === 120 ? "rgba(255,119,119,.28)" : "rgba(255,202,107,.23)";
    ctx.setLineDash([5, 5]);
    ctx.beginPath(); ctx.moveTo(pad.left, y(limit)); ctx.lineTo(rect.width - pad.right, y(limit)); ctx.stroke();
    ctx.fillText(`${limit} kW`, 4, y(limit) + 3);
  });
  ctx.setLineDash([]);
  const stroke = ctx.createLinearGradient(pad.left, 0, rect.width, 0);
  stroke.addColorStop(0, "#79e5b0"); stroke.addColorStop(1, "#c9f56f");
  ctx.strokeStyle = stroke; ctx.lineWidth = 3; ctx.lineJoin = "round";
  ctx.beginPath();
  values.forEach((value, index) => index ? ctx.lineTo(x(index), y(value)) : ctx.moveTo(x(index), y(value)));
  ctx.stroke();
  const fill = ctx.createLinearGradient(0, pad.top, 0, rect.height);
  fill.addColorStop(0, "rgba(201,245,111,.2)"); fill.addColorStop(1, "rgba(121,229,176,0)");
  ctx.lineTo(x(values.length - 1), rect.height - pad.bottom); ctx.lineTo(x(0), rect.height - pad.bottom); ctx.closePath();
  ctx.fillStyle = fill; ctx.fill();
  ui.empty.hidden = true;
}

$("#refresh-button").addEventListener("click", () => load());
$("#add-button").addEventListener("click", () => {
  ui.form.reset();
  ui.form.demand_kw.value = "80";
  ui.form.occupied.checked = true;
  ui.form.timestamp.value = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 16);
  ui.formStatus.textContent = "";
  ui.dialog.showModal();
});
$("#close-button").addEventListener("click", () => ui.dialog.close());

ui.form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(ui.form);
  const payload = {
    building_id: data.get("building_id").trim(),
    timestamp: new Date(data.get("timestamp")).toISOString(),
    demand_kw: Number(data.get("demand_kw")),
    occupied: data.get("occupied") === "on"
  };
  try {
    await api("/readings", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(payload)});
    ui.dialog.close();
    await load(payload.building_id);
  } catch (error) {
    ui.formStatus.textContent = error.message;
  }
});

document.querySelectorAll("[data-scenario]").forEach((button) => {
  button.addEventListener("click", async () => {
    const buttons = document.querySelectorAll("[data-scenario]");
    buttons.forEach((item) => item.disabled = true);
    ui.scenarioStatus.textContent = "Generating interval readings…";
    try {
      const result = await api(`/demo/${button.dataset.scenario}`, {method: "POST"});
      ui.scenarioStatus.textContent = `${result.building_id} created`;
      await load(result.building_id);
    } catch (error) {
      ui.scenarioStatus.textContent = error.message;
    } finally {
      buttons.forEach((item) => item.disabled = false);
    }
  });
});

window.addEventListener("resize", () => {
  const item = state.buildings.find((building) => building.id === state.selected);
  if (item) draw(item.readings);
});

function compact(value) {
  return Intl.NumberFormat("en", {maximumFractionDigits: 1, notation: value >= 10000 ? "compact" : "standard"}).format(value);
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[character]));
}

load();
