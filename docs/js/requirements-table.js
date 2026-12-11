// Renders requirements.csv as an interactive DataTable.
// Column names are DCMI Metadata Terms or catalogue extensions, defined in schema.json.
// Data files are copied to docs/data/ at build time by hooks/prepare.py.
(function () {
  const DATA = "../../data/";
  const NARROW = window.matchMedia("(max-width: 760px)").matches;
  // On phones only ID, title, priority and status are shown; the rest is in the detail row.
  const VISIBLE = NARROW ? ["identifier", "title", "priority", "status"]
                         : ["identifier", "title", "description", "subject", "isPartOf", "priority", "status"];
  const PANES = ["level", "subject", "priority", "status", "audience", "type", "statusScope", "source", "addressingServices"];
  const META = "Meta-requirement";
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

  Promise.all([
    fetchCsv("requirements.csv"),
    fetchCsv("sources.csv"),
    fetch(DATA + "schema.json").then((r) => r.json()),
  ]).then(([rows, sources, schema]) => {
    const sourceMap = Object.fromEntries(sources.map((s) => [s.Code, s]));
    const field = Object.fromEntries(schema.fields.map((f) => [f.name, f]));
    const label = (name) => (field[name] || {}).label || name;
    const byId = Object.fromEntries(rows.map((r) => [r.identifier, r]));
    const kidsOf = (id) => rows.filter((r) => r.isPartOf === id && r.status !== "Withdrawn");
    const derived = (id) => {
      const kids = kidsOf(id);
      const done = kids.filter((k) => k.status === "Implemented" || k.status === "Implemented in parts").length;
      return `${done}/${kids.length} implemented`;
    };
    const link = (id) => `<a href="#${esc(id)}" title="${esc((byId[id] || {}).title)}">${esc(id)}</a>`;
    renderSummary(rows);

    const columns = [{ className: "dt-control", orderable: false, data: null, defaultContent: "", title: "" }].concat(
      schema.fields.map((f) => {
        const name = f.name;
        const col = {
          data: name,
          title: f.label,
          visible: VISIBLE.includes(name),
        };
        if (name === "identifier") {
          col.render = (d, type, row) =>
            type === "display"
              ? `<a class="req-id" href="#${esc(d)}">${esc(d)}</a>${row.level === META ? '<br><span class="level-tag">Meta</span>' : ""}`
              : d;
        } else if (name === "isPartOf" || name === "isReplacedBy") {
          col.render = (d, type) => (type === "display" && d ? link(d) : d);
        } else if (name === "priority") {
          col.render = (d, type) =>
            type === "sort" ? PRIORITY_ORDER[d] || 9 : type === "display" ? `<span class="badge prio-${slug(d)}">${esc(d)}</span>` : d;
        } else if (name === "status") {
          col.searchPanes = { orthogonal: "sp" };
          col.render = (d, type, row) =>
            type === "sp" ? d
              : type === "sort" ? STATUS_ORDER[d] || 9
              : type === "display"
                ? (d ? `<span class="badge status-${slug(d)}">${esc(d)}</span>${row.statusScope ? `<br><small>${esc(row.statusScope)}</small>` : ""}` : "")
                  + (row.level === META ? `<br><small class="derived">${derived(row.identifier)}</small>` : "")
              : d || (row.level === META ? "(derived)" : "");
        } else if (name === "title") {
          col.render = (d, type) => (type === "display" ? `<strong>${esc(d)}</strong>` : d);
        } else if (f.multiple) {
          col.render = (d, type) => {
            const items = split(d);
            if (type === "sp") return name === "addressingServices" ? [...new Set(items.map(serviceName))] : items;
            if (type !== "display") return d;
            return name === "relation" ? items.map(link).join(", ") : items.map(esc).join("<br>");
          };
          col.searchPanes = { orthogonal: "sp" };
        } else {
          col.render = (d, type) => (type === "display" ? esc(d) : d);
        }
        col.searchPanes = PANES.includes(name)
          ? Object.assign(col.searchPanes || {}, { show: true, header: f.label })
          : { show: false };
        return col;
      })
    );

    const showWithdrawn = document.getElementById("show-withdrawn");
    DataTable.ext.search.push((settings, data, idx) =>
      settings.nTable.id !== "req-table" || showWithdrawn.checked || rows[idx].status !== "Withdrawn");
    showWithdrawn.addEventListener("change", () => table.draw());

    // export the visible data columns (not the expand control), with plain labels as headers
    const exportOptions = () => ({
      columns: (idx) => idx > 0 && table.column(idx).visible(),
      orthogonal: "export",
    });
    const table = new DataTable("#req-table", {
      createdRow: (tr, r) => {
        if (r.level === META) tr.classList.add("meta-row");
        if (r.status === "Withdrawn") tr.classList.add("withdrawn-row");
      },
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
            { extend: "csvHtml5", text: "CSV", exportOptions: exportOptions() },
            { extend: "excelHtml5", text: "Excel", exportOptions: exportOptions() },
            { extend: "copy", text: "Copy", exportOptions: exportOptions() },
          ],
        },
        topEnd: "search",
      },
      language: { searchPanes: { collapse: { 0: "Filter", _: "Filter (%d)" } } },
      initComplete: function () {
        // show the DCMI term (or extension) of each column as tooltip on its header
        this.api().columns().every(function (idx) {
          if (idx > 0) this.header().title = schema.fields[idx - 1].term;
        });
      },
    });

    function details(r) {
      const src = split(r.source)
        .map((c) => {
          const s = sourceMap[c];
          return s ? `<span class="code" title="${esc(s.Description)}">${esc(c)}</span> ${esc(s.Source)}` : esc(c);
        })
        .join("<br>");
      const item = (name, value, text) => (value ? `<dt title="${esc((field[name] || {}).term || "")}">${esc(text || label(name))}</dt><dd>${value}</dd>` : "");
      const kids = r.level === META
        ? kidsOf(r.identifier).map((k) => `${link(k.identifier)} ${esc(k.title)} · ${esc(k.priority)} · ${esc(k.status)}`).join("<br>")
        : "";
      return `<dl class="req-details">
        ${item("level", esc(r.level))}
        ${item("isPartOf", r.isPartOf ? `${link(r.isPartOf)} ${esc((byId[r.isPartOf] || {}).title)}` : "", "Part of")}
        ${item("hasPart", kids, "Sub-requirements")}
        ${NARROW ? item("description", esc(r.description)) + item("subject", esc(r.subject)) : ""}
        ${item("possibleSolution", esc(r.possibleSolution))}
        ${item("rationale", esc(r.rationale))}
        ${item("type", `${esc(r.type)} · ${esc(r.audience)}`, "Type / Role")}
        ${item("status", `${esc(r.status)}${r.statusScope ? " (" + esc(r.statusScope) + ")" : ""}`)}
        ${item("addressingServices", split(r.addressingServices).map(esc).join("<br>"))}
        ${item("validationOfGoal", esc(r.validationOfGoal))}
        ${item("relation", split(r.relation).map(link).join(", "))}
        ${item("isReplacedBy", r.isReplacedBy ? link(r.isReplacedBy) : "")}
        ${item("source", src)}
        ${item("contributor", esc(r.contributor))}
        ${item("modified", esc(r.modified))}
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
      if (byId[id] && byId[id].status === "Withdrawn" && !showWithdrawn.checked) showWithdrawn.checked = true;
      table.search(id).draw();
      const idx = table.rows((i, d) => d.identifier === id).indexes();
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

  function renderSummary(all) {
    const live = all.filter((r) => r.status !== "Withdrawn");
    const rows = live.filter((r) => r.level !== META);
    const count = (f, v) => rows.filter((r) => r[f] === v).length;
    document.getElementById("req-summary").innerHTML = `
      <div><b>${live.length - rows.length}</b><span>meta-requirements</span></div>
      <div><b>${rows.length}</b><span>requirements</span></div>
      <div><b>${count("priority", "Must")}</b><span>Must</span></div>
      <div><b>${count("status", "Implemented") + count("status", "Implemented in parts")}</b><span>implemented (incl. in parts)</span></div>
      <div><b>${count("status", "Not covered")}</b><span>not covered</span></div>`;
  }
})();
