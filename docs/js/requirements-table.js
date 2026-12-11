// Renders requirements.csv as an interactive DataTable.
// Data files are copied to docs/data/ at build time by hooks/prepare.py.
(function () {
  const DATA = "../../data/";
  const NARROW = window.matchMedia("(max-width: 760px)").matches;
  // On phones only ID, title, priority and status are shown; the rest is in the detail row.
  const VISIBLE = NARROW ? ["Identifier", "Title", "Priority", "Status"]
                         : ["Identifier", "Title", "Description", "Category", "Role", "Priority", "Status"];
  const PANES = ["Category", "Priority", "Status", "Role", "Req. Type", "Status Scope", "Sources", "Addressing Services"];
  const MULTI = ["Sources", "Addressing Services", "Related Requirements"];
  const PRIORITY_ORDER = { "Must": 1, "Should": 2, "Could": 3, "Won't (this phase)": 4 };
  const STATUS_ORDER = { "Implemented": 1, "Implemented in parts": 2, "In development": 3, "Planned": 4,
                         "Under discussion": 5, "Not covered": 6, "Withdrawn": 7 };

  const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const split = (s) => String(s ?? "").split(";").map((x) => x.trim()).filter(Boolean);
  const slug = (s) => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-");
  // Service names without the "(status)" suffix, for filtering
  const serviceName = (s) => s.replace(/\s*\((implemented|planned|in development)\)$/i, "");

  function fetchCsv(file) {
    return fetch(DATA + file)
      .then((r) => r.text())
      .then((t) => Papa.parse(t, { header: true, skipEmptyLines: true }).data);
  }

  Promise.all([fetchCsv("requirements.csv"), fetchCsv("sources.csv")]).then(([rows, sources]) => {
    const sourceMap = Object.fromEntries(sources.map((s) => [s.Code, s]));
    const fields = Object.keys(rows[0]);
    renderSummary(rows);

    const columns = [{ className: "dt-control", orderable: false, data: null, defaultContent: "", title: "" }].concat(
      fields.map((f) => {
        // dots in field names (e.g. "Req. Type") must be escaped, otherwise DataTables reads them as nested properties
        const col = { data: f.replace(/\./g, "\\."), title: f, visible: VISIBLE.includes(f) };
        if (f === "Identifier") {
          col.render = (d, type) => (type === "display" ? `<a class="req-id" href="#${esc(d)}">${esc(d)}</a>` : d);
        } else if (f === "Priority") {
          col.render = (d, type) =>
            type === "sort" ? PRIORITY_ORDER[d] || 9 : type === "display" ? `<span class="badge prio-${slug(d)}">${esc(d)}</span>` : d;
        } else if (f === "Status") {
          col.searchPanes = { orthogonal: "sp" };
          col.render = (d, type, row) =>
            type === "sp" ? d
              : type === "sort" ? STATUS_ORDER[d] || 9
              : type === "display" ? `<span class="badge status-${slug(d)}">${esc(d)}</span>${row["Status Scope"] ? `<br><small>${esc(row["Status Scope"])}</small>` : ""}`
              : d;
        } else if (f === "Title") {
          col.render = (d, type) => (type === "display" ? `<strong>${esc(d)}</strong>` : d);
        } else if (MULTI.includes(f)) {
          col.render = (d, type) => {
            const items = split(d);
            if (type === "sp") return f === "Addressing Services" ? [...new Set(items.map(serviceName))] : items;
            return type === "display" ? items.map(esc).join("<br>") : d;
          };
          col.searchPanes = { orthogonal: "sp" };
        } else {
          col.render = (d, type) => (type === "display" ? esc(d) : d);
        }
        if (PANES.includes(f)) col.searchPanes = Object.assign(col.searchPanes || {}, { show: true });
        else col.searchPanes = { show: false };
        return col;
      })
    );

    const table = new DataTable("#req-table", {
      data: rows,
      columns: columns,
      order: [],
      pageLength: 50,
      lengthMenu: [10, 25, 50, 100],
      fixedHeader: true,
      autoWidth: false,
      layout: {
        topStart: {
          buttons: [
            { extend: "searchPanes", text: "Filter", config: { cascadePanes: true, layout: "columns-4", initCollapsed: false } },
            { extend: "colvis", text: "Columns", columns: ":not(.dt-control)" },
            { extend: "csvHtml5", text: "CSV", exportOptions: { columns: ":visible:not(.dt-control)", orthogonal: "export" } },
            { extend: "excelHtml5", text: "Excel", exportOptions: { columns: ":visible:not(.dt-control)", orthogonal: "export" } },
            { extend: "copy", text: "Copy", exportOptions: { columns: ":visible:not(.dt-control)", orthogonal: "export" } },
          ],
        },
        topEnd: "search",
      },
      language: { searchPanes: { collapse: { 0: "Filter", _: "Filter (%d)" } } },
    });

    function details(r) {
      const src = split(r.Sources)
        .map((c) => {
          const s = sourceMap[c];
          return s ? `<span class="code" title="${esc(s.Description)}">${esc(c)}</span> ${esc(s.Source)}` : esc(c);
        })
        .join("<br>");
      const rel = split(r["Related Requirements"]).map((id) => `<a href="#${esc(id)}">${esc(id)}</a>`).join(", ");
      const item = (label, value) => (value ? `<dt>${label}</dt><dd>${value}</dd>` : "");
      return `<dl class="req-details">
        ${NARROW ? item("Requirement", esc(r.Description)) + item("Category", esc(r.Category)) + item("Role", esc(r.Role)) : ""}
        ${item("Rationale", esc(r.Rationale))}
        ${item("Type / Role", `${esc(r["Req. Type"])} · ${esc(r.Role)}`)}
        ${item("Status", `${esc(r.Status)}${r["Status Scope"] ? " (" + esc(r["Status Scope"]) + ")" : ""}`)}
        ${item("Addressed by", split(r["Addressing Services"]).map(esc).join("<br>"))}
        ${item("Possible solution", esc(r["Possible Solution"]))}
        ${item("Validation of goal", esc(r["Validation of Goal"]))}
        ${item("Related", rel)}
        ${item("Sources", src)}
        ${item("Responsibility", esc(r.Responsibility))}
      </dl>`;
    }

    function toggle(tr) {
      const row = table.row(tr);
      if (row.child.isShown()) {
        row.child.hide();
        tr.classList.remove("shown");
      } else {
        row.child(details(row.data())).show();
        tr.classList.add("shown");
      }
    }

    table.on("click", "tbody tr", function (e) {
      if (e.target.closest("a") || this.classList.contains("child") || !table.row(this).data()) return;
      toggle(this);
    });

    function openFromHash() {
      const id = decodeURIComponent(location.hash.slice(1));
      if (!/^[A-Z]{2,3}-\d{2}$/.test(id)) return;
      table.searchPanes.clearSelections();
      table.search(id).draw();
      const idx = table.rows((i, d) => d.Identifier === id).indexes();
      if (!idx.length) return;
      const tr = table.row(idx[0]).node();
      if (!table.row(idx[0]).child.isShown()) toggle(tr);
      tr.classList.add("highlight");
      tr.scrollIntoView({ block: "center" });
    }
    window.addEventListener("hashchange", openFromHash);
    openFromHash();
  }).catch((err) => {
    console.error(err);
    document.getElementById("req-summary").innerHTML =
      `<p>The table could not be loaded (${esc(err.message)}). The data is available as <a href="${DATA}requirements.csv">CSV</a>.</p>`;
  });

  function renderSummary(rows) {
    const count = (f, v) => rows.filter((r) => r[f] === v).length;
    const el = document.getElementById("req-summary");
    const cats = [...new Set(rows.map((r) => r.Category))].length;
    el.innerHTML = `
      <div><b>${rows.length}</b><span>requirements</span></div>
      <div><b>${cats}</b><span>categories</span></div>
      <div><b>${count("Priority", "Must")}</b><span>Must</span></div>
      <div><b>${count("Status", "Implemented") + count("Status", "Implemented in parts")}</b><span>implemented (incl. in parts)</span></div>
      <div><b>${count("Status", "Not covered")}</b><span>not covered</span></div>`;
  }
})();
