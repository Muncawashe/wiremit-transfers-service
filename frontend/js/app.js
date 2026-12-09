"use strict";

const cfg = window.APP_CONFIG;
const $ = (id) => document.getElementById(id);

const els = {
  health: $("health"),
  form: $("transfer-form"),
  customer: $("customer"),
  recipient: $("recipient"),
  amount: $("amount"),
  previewFee: $("preview-fee"),
  previewTotal: $("preview-total"),
  submit: $("submit"),
  formMessage: $("form-message"),
  statusFilter: $("status-filter"),
  listMessage: $("list-message"),
  rows: $("transfer-rows"),
  rowTemplate: $("row-template"),
};

// Returns parsed JSON, or throws the API error message
async function api(path, options = {}) {
  const response = await fetch(cfg.API_BASE + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(body.error || `Request failed (${response.status})`);
  }
  return body;
}

function addOption(select, value, label) {
  const option = document.createElement("option");
  option.value = value;
  option.textContent = label;
  select.appendChild(option);
}

function currentCustomer() {
  return cfg.CUSTOMERS.find((c) => c.id === els.customer.value);
}

function recipientName(customer, recipientId) {
  const match = customer.recipients.find((r) => r.id === recipientId);
  return match ? match.name : recipientId;
}

function showMessage(el, text, kind) {
  el.textContent = text;
  el.className = `message ${kind || ""}`;
}

// Integer cents avoid float rounding errors in the preview
function amountToCents(text) {
  if (!/^\d+(\.\d{1,2})?$/.test(text.trim())) return null;
  const [whole, frac = ""] = text.trim().split(".");
  return Number(whole) * 100 + Number(frac.padEnd(2, "0"));
}

function formatCents(cents) {
  return (cents / 100).toFixed(2);
}

function updatePreview() {
  const cents = amountToCents(els.amount.value);
  if (cents === null || cents <= 0) {
    els.previewFee.textContent = "–";
    els.previewTotal.textContent = "–";
    return;
  }
  // Half-up rounding to whole cents, then apply minimum
  const percentFee = Math.floor((cents * cfg.FEE_RATE_PERCENT + 50) / 100);
  const fee = Math.max(percentFee, cfg.MIN_FEE_CENTS);
  els.previewFee.textContent = `$${formatCents(fee)}`;
  els.previewTotal.textContent = `$${formatCents(cents + fee)}`;
}

function fillRecipients() {
  els.recipient.replaceChildren();
  const customer = currentCustomer();
  if (customer.recipients.length === 0) {
    addOption(els.recipient, "", "No saved recipients");
  }
  customer.recipients.forEach((r) => addOption(els.recipient, r.id, r.name));
}

function renderTransfers(transfers) {
  const customer = currentCustomer();
  els.rows.replaceChildren();
  for (const t of transfers) {
    const row = els.rowTemplate.content.firstElementChild.cloneNode(true);
    const set = (field, value) => {
      row.querySelector(`[data-field="${field}"]`).textContent = value;
    };
    set("createdAt", t.createdAt.replace("T", " ").replace("Z", ""));
    set("recipient", recipientName(customer, t.recipientId));
    set("amount", t.amount);
    set("fee", t.fee);
    set("total", t.total);
    set("status", t.status);
    row.querySelector(".badge").classList.add(`badge-${t.status.toLowerCase()}`);

    const cancel = row.querySelector('[data-action="cancel"]');
    if (t.status === "PENDING") {
      cancel.hidden = false;
      cancel.addEventListener("click", () => cancelTransfer(t.id, cancel));
    }
    els.rows.appendChild(row);
  }
}

async function loadTransfers() {
  const status = els.statusFilter.value;
  const query = status ? `?status=${encodeURIComponent(status)}` : "";
  try {
    const transfers = await api(cfg.PATHS.customerTransfers(els.customer.value) + query);
    renderTransfers(transfers);
    showMessage(els.listMessage, transfers.length ? "" : "No transfers to show.");
  } catch (err) {
    els.rows.replaceChildren();
    showMessage(els.listMessage, err.message, "error");
  }
}

async function cancelTransfer(id, button) {
  button.disabled = true;
  try {
    await api(cfg.PATHS.cancel(id), { method: "PATCH" });
    showMessage(els.listMessage, "Transfer cancelled.", "success");
  } catch (err) {
    showMessage(els.listMessage, err.message, "error");
  }
  await loadTransfers();
}

async function createTransfer(event) {
  event.preventDefault();
  els.submit.disabled = true;
  showMessage(els.formMessage, "Sending…");
  try {
    const transfer = await api(cfg.PATHS.transfers, {
      method: "POST",
      body: JSON.stringify({
        customerId: els.customer.value,
        recipientId: els.recipient.value,
        // Send as a string so no float conversion happens
        amount: els.amount.value.trim(),
      }),
    });
    showMessage(
      els.formMessage,
      `Created: $${transfer.amount} + $${transfer.fee} fee = $${transfer.total} (${transfer.status})`,
      "success",
    );
    els.amount.value = "";
    updatePreview();
    await loadTransfers();
  } catch (err) {
    showMessage(els.formMessage, err.message, "error");
  } finally {
    els.submit.disabled = false;
  }
}

async function checkHealth() {
  try {
    await api(cfg.PATHS.health);
    els.health.textContent = "API online";
    els.health.className = "health ok";
  } catch {
    els.health.textContent = "API unavailable";
    els.health.className = "health down";
  }
}

function init() {
  cfg.CUSTOMERS.forEach((c) => addOption(els.customer, c.id, c.name));
  cfg.STATUSES.forEach((s) => addOption(els.statusFilter, s, s));
  fillRecipients();

  els.customer.addEventListener("change", () => {
    fillRecipients();
    showMessage(els.formMessage, "");
    loadTransfers();
  });
  els.statusFilter.addEventListener("change", loadTransfers);
  els.amount.addEventListener("input", updatePreview);
  els.form.addEventListener("submit", createTransfer);

  checkHealth();
  loadTransfers();
}

init();

// Show the text wordmark if the hosted logo fails
const logo = document.getElementById("brand-logo");
function showLogoFallback() {
  logo.hidden = true;
  document.getElementById("brand-fallback").hidden = false;
}
logo.addEventListener("error", showLogoFallback);
// It may have failed before this script ran
if (logo.complete && logo.naturalWidth === 0) showLogoFallback();
