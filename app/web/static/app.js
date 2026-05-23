(() => {
  const SELLER_KEY = "kzdocs.seller";
  const SELLER_FIELDS = [
    "seller.name", "seller.iin", "seller.bin", "seller.bank_name",
    "seller.bik", "seller.iik", "seller.kbe", "seller.address",
    "seller.phone", "seller.email",
  ];
  const OPTIONAL_FIELDS = new Set([
    "seller.bin", "seller.phone", "seller.email", "payment_due",
  ]);

  const NF = new Intl.NumberFormat("ru-RU", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

  function fmtMoney(n) {
    return NF.format(n).replace(/ /g, " ") + " ₸";
  }

  function $(sel, root = document) { return root.querySelector(sel); }
  function $$(sel, root = document) { return Array.from(root.querySelectorAll(sel)); }

  function readValue(input) {
    if (input.type === "checkbox") return input.checked;
    if (input.type === "number") {
      const v = input.value.trim();
      return v === "" ? "" : v;
    }
    return input.value;
  }

  // -------- Seller localStorage --------

  function i18n(key, vars) {
    const tpl = (window.I18N && window.I18N[key]) || key;
    if (!vars) return tpl;
    return tpl.replace(/\{(\w+)\}/g, (_, k) => (k in vars ? vars[k] : `{${k}}`));
  }

  function saveSeller(form) {
    const seller = {};
    for (const name of SELLER_FIELDS) {
      const el = form.querySelector(`[name="${name}"]`);
      if (el) seller[name] = el.value;
    }
    try {
      localStorage.setItem(SELLER_KEY, JSON.stringify(seller));
      toast(i18n("saved"));
    } catch (e) {
      toast(i18n("save_failed"), "error");
    }
  }

  function loadSeller(form) {
    try {
      const raw = localStorage.getItem(SELLER_KEY);
      if (!raw) {
        toast(i18n("no_saved"), "warn");
        return;
      }
      const data = JSON.parse(raw);
      let filled = 0;
      for (const name of SELLER_FIELDS) {
        const el = form.querySelector(`[name="${name}"]`);
        if (el && data[name] !== undefined) {
          el.value = data[name];
          filled++;
        }
      }
      toast(i18n("filled", { count: filled }));
    } catch (e) {
      toast(i18n("load_failed"), "error");
    }
  }

  function autoLoadSeller(form) {
    try {
      const raw = localStorage.getItem(SELLER_KEY);
      if (!raw) return;
      const data = JSON.parse(raw);
      for (const name of SELLER_FIELDS) {
        const el = form.querySelector(`[name="${name}"]`);
        if (el && !el.value && data[name]) el.value = data[name];
      }
    } catch {}
  }

  // -------- Items / services dynamic rows --------

  function addItemRow(form) {
    const tpl = form.querySelector("[data-item-template]");
    const body = form.querySelector("[data-items-body]");
    if (!tpl || !body) return;
    const node = tpl.content.firstElementChild.cloneNode(true);
    body.appendChild(node);
    recalcTotals(form);
  }

  function addServiceRow(form, value = "") {
    const tpl = form.querySelector("[data-service-template]");
    const body = form.querySelector("[data-services-body]");
    if (!tpl || !body) return;
    const node = tpl.content.firstElementChild.cloneNode(true);
    if (value) node.querySelector("input").value = value;
    body.appendChild(node);
  }

  function recalcTotals(form) {
    const rows = $$("[data-items-body] tr", form);
    let subtotal = 0;
    for (const row of rows) {
      const qty = parseFloat(row.querySelector('[name="item.quantity"]')?.value) || 0;
      const price = parseFloat(row.querySelector('[name="item.price"]')?.value) || 0;
      subtotal += qty * price;
    }
    const withVat = form.querySelector('[name="with_vat"]')?.checked || false;
    const vatRate = parseFloat(form.querySelector('[name="vat_rate"]')?.value) || 0;
    const vat = withVat ? subtotal * vatRate / 100 : 0;
    const grand = subtotal + vat;

    const subEl = form.querySelector("[data-total-subtotal]");
    const vatEl = form.querySelector("[data-total-vat]");
    const vatRow = form.querySelector("[data-total-vat-row]");
    const grandEl = form.querySelector("[data-total-grand]");
    if (subEl) subEl.textContent = fmtMoney(subtotal);
    if (vatEl) vatEl.textContent = fmtMoney(vat);
    if (vatRow) vatRow.classList.toggle("hidden", !withVat);
    if (grandEl) grandEl.textContent = fmtMoney(grand);
  }

  // -------- Collect form into JSON --------

  function collectForm(form) {
    const data = {};

    $$('input[name], textarea[name], select[name]', form).forEach(input => {
      const name = input.name;
      if (name.startsWith("item.") || name === "service") return;
      const value = readValue(input);
      if (value === "" && OPTIONAL_FIELDS.has(name)) return;
      if (name.includes(".")) {
        const [parent, child] = name.split(".");
        if (!data[parent]) data[parent] = {};
        data[parent][child] = value;
      } else {
        data[name] = value;
      }
    });

    const itemsBody = form.querySelector("[data-items-body]");
    if (itemsBody) {
      const items = [];
      for (const row of $$("tr", itemsBody)) {
        const item = {};
        let hasContent = false;
        for (const input of $$("input[name]", row)) {
          const key = input.name.replace("item.", "");
          item[key] = readValue(input);
          if (item[key] !== "" && item[key] !== null) hasContent = true;
        }
        if (hasContent) items.push(item);
      }
      data.items = items;
    }

    const servicesBody = form.querySelector("[data-services-body]");
    if (servicesBody) {
      const services = $$('input[name="service"]', servicesBody)
        .map(i => i.value.trim())
        .filter(Boolean);
      data.services = services;
    }

    return data;
  }

  // -------- Errors --------

  function formatValidationErrors(payload) {
    if (!payload?.detail) return i18n("validation");
    if (typeof payload.detail === "string") return payload.detail;
    return payload.detail
      .map(e => {
        const path = (e.loc || []).filter(p => p !== "body").join(".");
        return `${path}: ${e.msg}`;
      })
      .join("\n");
  }

  function showError(form, message) {
    const box = form.querySelector("#form-error");
    if (!box) return alert(message);
    box.textContent = message;
    box.classList.remove("hidden");
    box.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  function clearError(form) {
    const box = form.querySelector("#form-error");
    if (box) {
      box.textContent = "";
      box.classList.add("hidden");
    }
  }

  // -------- Toast --------

  let toastTimeout;
  function toast(msg, level = "info") {
    let el = document.getElementById("toast");
    if (!el) {
      el = document.createElement("div");
      el.id = "toast";
      el.className = "fixed bottom-4 left-1/2 -translate-x-1/2 px-4 py-2 rounded-lg shadow-lg text-sm text-white transition-opacity";
      document.body.appendChild(el);
    }
    const colors = { info: "bg-slate-900", warn: "bg-amber-600", error: "bg-red-700" };
    el.className = `fixed bottom-4 left-1/2 -translate-x-1/2 px-4 py-2 rounded-lg shadow-lg text-sm text-white ${colors[level] || colors.info}`;
    el.textContent = msg;
    el.style.opacity = "1";
    clearTimeout(toastTimeout);
    toastTimeout = setTimeout(() => { el.style.opacity = "0"; }, 2500);
  }

  // -------- Submit & download --------

  function filenameFromHeader(headerValue) {
    if (!headerValue) return null;
    const m = headerValue.match(/filename\*?=(?:UTF-8'')?["']?([^"';]+)/i);
    return m ? decodeURIComponent(m[1]) : null;
  }

  async function submitForm(form) {
    clearError(form);
    const submitBtn = form.querySelector('button[type="submit"]');
    if (submitBtn) { submitBtn.disabled = true; submitBtn.dataset.label = submitBtn.textContent; submitBtn.textContent = i18n("submitting"); }
    try {
      const data = collectForm(form);
      const res = await fetch(form.dataset.endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      if (!res.ok) {
        let payload = null;
        try { payload = await res.json(); } catch {}
        showError(form, payload ? formatValidationErrors(payload) : i18n("server_error", { status: res.status }));
        return;
      }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filenameFromHeader(res.headers.get("content-disposition"))
        || `${form.dataset.filenamePrefix || "document"}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      toast(i18n("pdf_ready"));
    } catch (e) {
      showError(form, i18n("pdf_failed", { message: e.message }));
    } finally {
      if (submitBtn) { submitBtn.disabled = false; submitBtn.textContent = submitBtn.dataset.label || i18n("submit"); }
    }
  }

  // -------- Init --------

  function todayISO() {
    const d = new Date();
    const p = n => String(n).padStart(2, "0");
    return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
  }

  function init() {
    const form = document.getElementById("doc-form");
    if (!form) return;

    // Default-today dates
    $$("[data-default-today]", form).forEach(el => { if (!el.value) el.value = todayISO(); });

    // Seller from localStorage
    autoLoadSeller(form);

    // First item row + first service row
    if (form.querySelector("[data-items-body]")) addItemRow(form);
    if (form.querySelector("[data-services-body]")) addServiceRow(form);

    // Event delegation
    form.addEventListener("click", (ev) => {
      const target = ev.target.closest("[data-act]");
      if (!target) return;
      const act = target.dataset.act;
      if (act === "seller-save") saveSeller(form);
      else if (act === "seller-load") loadSeller(form);
      else if (act === "add-item") addItemRow(form);
      else if (act === "del-item") { target.closest("tr").remove(); recalcTotals(form); }
      else if (act === "add-service") addServiceRow(form);
      else if (act === "del-service") target.closest("[data-services-body] > div, [data-services-body] > *")?.remove();
    });

    form.addEventListener("input", (ev) => {
      if (ev.target.matches('[name^="item."], [name="with_vat"], [name="vat_rate"]')) {
        recalcTotals(form);
      }
    });

    form.addEventListener("change", (ev) => {
      if (ev.target.name === "with_vat") recalcTotals(form);
    });

    form.addEventListener("submit", (ev) => {
      ev.preventDefault();
      submitForm(form);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
