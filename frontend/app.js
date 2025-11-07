'use strict';

const API_BASE = 'http://localhost:8000';

const hazardLabels = {
  wildfire: 'Wildfire',
  flood: 'Flood',
  extreme_heat: 'Extreme Heat'
};

const severitySpan = document.getElementById('severity-value');
const severityInput = document.getElementById('severity');
const form = document.getElementById('scenario-form');
const riskList = document.getElementById('risk-list');
const resourceList = document.getElementById('resource-list');
const actionContainer = document.getElementById('action-plan');
const commsContainer = document.getElementById('comms');
const volunteerList = document.getElementById('volunteers');

const loadingEl = document.createElement('span');
loadingEl.className = 'loading';
loadingEl.innerHTML = '<span class="spinner">⏳</span> Running simulation…';
form.appendChild(loadingEl);

severityInput.addEventListener('input', () => {
  severitySpan.textContent = Number.parseFloat(severityInput.value).toFixed(1);
});

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  loadingEl.classList.add('active');
  clearUI();

  const payload = {
    hazard: document.getElementById('hazard').value,
    severity: Number.parseFloat(document.getElementById('severity').value),
    location: document.getElementById('location').value,
    population: Number.parseInt(document.getElementById('population').value, 10)
  };

  try {
    const response = await fetch(`${API_BASE}/api/scenario`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      throw new Error(`API error ${response.status}`);
    }

    const data = await response.json();
    renderScenario(data);
  } catch (error) {
    alert(`Failed to run scenario: ${error.message}`);
  } finally {
    loadingEl.classList.remove('active');
  }
});

function clearUI() {
  riskList.innerHTML = '';
  resourceList.innerHTML = '';
  actionContainer.innerHTML = '';
  commsContainer.innerHTML = '';
  volunteerList.innerHTML = '';
}

function renderScenario(data) {
  document.title = `BeaconShield – ${hazardLabels[data.hazard]} @ ${data.location}`;

  data.risk_summary.forEach((risk) => {
    const li = document.createElement('li');
    li.innerHTML = `
      <strong>${risk.name}</strong>
      <span class="badge ${risk.level}">${risk.level}</span>
      <div class="detail">${risk.detail}</div>
    `;
    riskList.appendChild(li);
  });

  data.resource_needs.forEach((need) => {
    const li = document.createElement('li');
    li.innerHTML = `
      <strong>${need.category}</strong>
      <div>${need.quantity} requested ${need.notes ? `• ${need.notes}` : ''}</div>
    `;
    resourceList.appendChild(li);
  });

  data.action_plan.forEach((item) => {
    const wrapper = document.createElement('div');
    wrapper.className = 'action-item';
    const checklist = item.checklist
      .map((entry) => `<li>${entry}</li>`)
      .join('');
    wrapper.innerHTML = `
      <h4>${item.role}</h4>
      <p>${item.summary}</p>
      <ul>${checklist}</ul>
    `;
    actionContainer.appendChild(wrapper);
  });

  data.communication.forEach((msg) => {
    const wrapper = document.createElement('div');
    wrapper.className = 'comm-item';
    wrapper.innerHTML = `
      <h4>${msg.audience} – ${msg.channel}</h4>
      <p>${msg.body}</p>
    `;
    commsContainer.appendChild(wrapper);
  });

  data.volunteer_assignments.forEach((assignment) => {
    const li = document.createElement('li');
    li.innerHTML = `
      <strong>${assignment.volunteer_id}</strong>
      <div>${assignment.task}</div>
      <small>Skills: ${assignment.skills.join(', ')} • ETA ${assignment.eta_minutes} min</small>
    `;
    volunteerList.appendChild(li);
  });
}
