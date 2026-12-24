// Exact mirror of organizer.py categorization rules and safety logic
const CATEGORY_EXTENSIONS = {
  Documents: [".pdf", ".doc", ".docx", ".txt", ".ppt", ".pptx", ".xls", ".xlsx", ".csv"],
  Images: [".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".bmp"],
  Videos: [".mp4", ".mkv", ".avi", ".mov", ".wmv"],
  Audio: [".mp3", ".wav", ".aac", ".flac"],
  Archives: [".zip", ".rar", ".7z", ".tar", ".gz"],
  Code: [".py", ".java", ".cpp", ".js", ".html", ".css", ".json", ".sql"],
};

const DEFAULT_CATEGORY = "Others";
const CATEGORY_ORDER = [...Object.keys(CATEGORY_EXTENSIONS), DEFAULT_CATEGORY];
const COMPOUND_SUFFIXES = [".tar.gz", ".tar.bz2", ".tar.xz"];

const EXTENSION_TO_CATEGORY = {};
for (const [category, extensions] of Object.entries(CATEGORY_EXTENSIONS)) {
  for (const ext of extensions) {
    EXTENSION_TO_CATEGORY[ext.toLowerCase()] = category;
  }
}

const DEFAULT_SAMPLE_TOP_LEVEL = [
  { name: "report.pdf", locked: false },
  { name: "notes.docx", locked: false },
  { name: "budget.XLSX", locked: false },
  { name: "locked_invoice.pdf", locked: true },
  { name: "vacation.jpg", locked: false },
  { name: "banner.PNG", locked: false },
  { name: "demo_clip.mp4", locked: false },
  { name: "podcast.mp3", locked: false },
  { name: "backup.zip", locked: false },
  { name: "dataset.tar.gz", locked: false },
  { name: "analysis.py", locked: false },
  { name: "schema.sql", locked: false },
  { name: "unknown_file.dat", locked: false },
  { name: ".hidden_env", locked: false },
  { name: "organizer.log", locked: false },
];

const DEFAULT_EXISTING_FOLDERS = {
  Documents: ["report.pdf"],
  Archives: ["dataset.tar.gz"],
};

let state = {
  folderLabel: "~/Downloads",
  topLevel: [],
  folders: {},
  logs: [],
  lastResult: null,
  readOnlyLocal: false,
};

const els = {
  modeBadge: document.getElementById("modeBadge"),
  addFileForm: document.getElementById("addFileForm"),
  fileNameInput: document.getElementById("fileNameInput"),
  skipHiddenToggle: document.getElementById("skipHiddenToggle"),
  simulatePermissionToggle: document.getElementById("simulatePermissionToggle"),
  dropZone: document.getElementById("dropZone"),
  pickLocalFolderBtn: document.getElementById("pickLocalFolderBtn"),
  loadSampleBtn: document.getElementById("loadSampleBtn"),
  clearFilesBtn: document.getElementById("clearFilesBtn"),
  previewBtn: document.getElementById("previewBtn"),
  organizeBtn: document.getElementById("organizeBtn"),
  downloadLogBtn: document.getElementById("downloadLogBtn"),
  confirmBar: document.getElementById("confirmBar"),
  confirmText: document.getElementById("confirmText"),
  confirmYesBtn: document.getElementById("confirmYesBtn"),
  confirmNoBtn: document.getElementById("confirmNoBtn"),
  topLevelCount: document.getElementById("topLevelCount"),
  sourceFileList: document.getElementById("sourceFileList"),
  summaryOutput: document.getElementById("summaryOutput"),
  runStatus: document.getElementById("runStatus"),
  foldersHeading: document.getElementById("foldersHeading"),
  categoryGrid: document.getElementById("categoryGrid"),
  logOutput: document.getElementById("logOutput"),
  rulesGrid: document.getElementById("rulesGrid"),
};

function nowStamp() {
  const d = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
}

function splitFilename(filename) {
  const lower = filename.toLowerCase();
  for (const compound of COMPOUND_SUFFIXES) {
    if (lower.endsWith(compound) && filename.length > compound.length) {
      const idx = filename.length - compound.length;
      return [filename.slice(0, idx), filename.slice(idx)];
    }
  }
  const lastDot = filename.lastIndexOf(".");
  if (lastDot <= 0) return [filename, ""];
  return [filename.slice(0, lastDot), filename.slice(lastDot)];
}

function getFileCategory(filename) {
  const [, suffix] = splitFilename(filename);
  if (!suffix) return DEFAULT_CATEGORY;
  if (COMPOUND_SUFFIXES.includes(suffix.toLowerCase())) {
    const extOnly = suffix.slice(suffix.lastIndexOf(".")).toLowerCase();
    return EXTENSION_TO_CATEGORY[extOnly] || DEFAULT_CATEGORY;
  }
  return EXTENSION_TO_CATEGORY[suffix.toLowerCase()] || DEFAULT_CATEGORY;
}

function generateUniqueFilename(existingNames, reservedNames, filename) {
  const exists = (name) =>
    existingNames.has(name.toLowerCase()) || reservedNames.has(name.toLowerCase());

  if (!exists(filename)) return { finalName: filename, renamed: false };

  const [stem, suffix] = splitFilename(filename);
  let counter = 1;
  while (true) {
    const candidate = `${stem}_${counter}${suffix}`;
    if (!exists(candidate)) return { finalName: candidate, renamed: true };
    counter += 1;
  }
}

function pushLog(level, action, src, dst, detail) {
  const ts = nowStamp();
  const parts = [`ACTION=${action}`];
  if (src) parts.push(`SRC=${src}`);
  if (dst) parts.push(`DST=${dst}`);
  if (detail) parts.push(`DETAIL=${detail}`);
  parts.push(`TIME=${ts}`);
  state.logs.push(`${ts} | ${level.padEnd(7, " ")} | ${parts.join(" | ")}`);
}

function runOrganizer(dryRun) {
  const skipHidden = els.skipHiddenToggle.checked;
  const simulatePerm = els.simulatePermissionToggle.checked;
  const modeLabel = dryRun ? "DRY-RUN" : "ORGANIZE";

  const workingFolders = {};
  for (const [cat, files] of Object.entries(state.folders)) {
    workingFolders[cat] = [...files];
  }

  const operations = [];
  const skipped = [];
  const failed = [];
  const categoryCounts = {};
  const remainingTopLevel = [];
  const reservedByCategory = {};

  pushLog("INFO", `${modeLabel}_START`, state.folderLabel, null, `Started ${modeLabel.toLowerCase()} operation`);

  const sortedTop = [...state.topLevel].sort((a, b) =>
    a.name.toLowerCase().localeCompare(b.name.toLowerCase())
  );

  for (const item of sortedTop) {
    const srcPath = `${state.folderLabel}/${item.name}`;

    if (item.name.toLowerCase() === "organizer.log") {
      const reason = "Protected organizer/log file";
      skipped.push({ name: item.name, reason });
      remainingTopLevel.push(item);
      pushLog("INFO", "SKIPPED", srcPath, null, reason);
      continue;
    }

    if (skipHidden && item.name.startsWith(".")) {
      const reason = "Hidden file skipped";
      skipped.push({ name: item.name, reason });
      remainingTopLevel.push(item);
      pushLog("INFO", "SKIPPED", srcPath, null, reason);
      continue;
    }

    const category = getFileCategory(item.name);
    const existingSet = new Set((workingFolders[category] || []).map((f) => f.toLowerCase()));
    const reservedSet = reservedByCategory[category] || (reservedByCategory[category] = new Set());
    const { finalName, renamed } = generateUniqueFilename(existingSet, reservedSet, item.name);
    const dstPath = `${state.folderLabel}/${category}/${finalName}`;

    if (!dryRun && simulatePerm && item.locked) {
      const err = "PermissionError: Simulated access denied (file in use)";
      failed.push({ name: item.name, error: err });
      remainingTopLevel.push(item);
      pushLog("ERROR", "FAILED", srcPath, dstPath, err);
      continue;
    }

    if (dryRun) {
      reservedSet.add(finalName.toLowerCase());
      operations.push({ source: item.name, destination: `${category}/${finalName}`, category, renamed });
      categoryCounts[category] = (categoryCounts[category] || 0) + 1;
      remainingTopLevel.push(item);
      pushLog(
        "INFO",
        "DRY-RUN",
        srcPath,
        dstPath,
        renamed ? `Would move to ${category} (renamed duplicate)` : `Would move to ${category}`
      );
      continue;
    }

    if (!workingFolders[category]) {
      workingFolders[category] = [];
      pushLog("INFO", "FOLDER_CREATED", null, `${state.folderLabel}/${category}`, `Created category folder '${category}'`);
    }

    workingFolders[category].push(finalName);
    operations.push({ source: item.name, destination: `${category}/${finalName}`, category, renamed });
    categoryCounts[category] = (categoryCounts[category] || 0) + 1;
    pushLog(
      "INFO",
      "MOVED",
      srcPath,
      dstPath,
      renamed ? `Moved to ${category} (renamed duplicate)` : `Moved to ${category}`
    );
  }

  const totalScanned = sortedTop.length;
  pushLog(
    "INFO",
    `${modeLabel}_END`,
    state.folderLabel,
    null,
    `Scanned=${totalScanned}, ${dryRun ? "Planned" : "Moved"}=${operations.length}, Skipped=${skipped.length}, Failed=${failed.length}`
  );

  if (!dryRun) {
    state.folders = workingFolders;
    state.topLevel = remainingTopLevel;
  }

  state.lastResult = {
    dryRun,
    totalScanned,
    organizedCount: operations.length,
    skippedCount: skipped.length,
    failedCount: failed.length,
    categoryCounts,
    operations,
    skipped,
    failed,
  };

  renderAll();
}

function formatSummary(result) {
  const divider = "--------------------------------";
  const header = result.dryRun
    ? "AUTOMATED FILE ORGANIZER (DRY-RUN)"
    : "AUTOMATED FILE ORGANIZER";
  const organizedLabel = result.dryRun ? "Planned to organize" : "Successfully organized";

  const lines = [
    header,
    divider,
    `Total files scanned: ${result.totalScanned}`,
    `${organizedLabel}: ${result.organizedCount}`,
    `Skipped files: ${result.skippedCount}`,
    `Failed operations: ${result.failedCount}`,
    divider,
    "",
  ];

  let printedAny = false;
  for (const cat of CATEGORY_ORDER) {
    const count = result.categoryCounts[cat] || 0;
    if (count > 0) {
      lines.push(`${cat}: ${count}`);
      printedAny = true;
    }
  }
  if (!printedAny) lines.push("No files categorized in this run.");

  if (result.operations.length > 0 && result.dryRun) {
    lines.push("", "Planned moves:");
    for (const op of result.operations) {
      lines.push(`  ${op.source} -> ${op.destination}${op.renamed ? " [renamed duplicate]" : ""}`);
    }
  }

  if (result.failed.length > 0) {
    lines.push("", "Failure details:");
    for (const f of result.failed) {
      lines.push(`  - ${f.name}: ${f.error}`);
    }
  }

  return lines.join("\n");
}

function renderAll() {
  els.modeBadge.textContent = state.readOnlyLocal
    ? `Local Read-Only Preview: ${state.folderLabel}`
    : `Simulated Folder: ${state.folderLabel}`;
  els.organizeBtn.disabled = state.readOnlyLocal;

  els.topLevelCount.textContent = String(state.topLevel.length);
  els.sourceFileList.innerHTML = "";

  if (state.topLevel.length === 0) {
    const empty = document.createElement("li");
    empty.className = "empty-note";
    empty.textContent = "No top-level files remaining.";
    els.sourceFileList.appendChild(empty);
  } else {
    for (let i = 0; i < state.topLevel.length; i += 1) {
      const item = state.topLevel[i];
      const li = document.createElement("li");
      li.className = "file-item";

      const meta = document.createElement("div");
      meta.className = "file-meta";

      const nameSpan = document.createElement("span");
      nameSpan.className = "file-name";
      nameSpan.textContent = item.name;
      meta.appendChild(nameSpan);

      const isLog = item.name.toLowerCase() === "organizer.log";
      const isHidden = els.skipHiddenToggle.checked && item.name.startsWith(".");
      const tag = document.createElement("span");
      if (isLog || isHidden) {
        tag.className = "tag tag-Skip";
        tag.textContent = isLog ? "Protected" : "Hidden";
      } else {
        const cat = getFileCategory(item.name);
        tag.className = `tag tag-${cat}`;
        tag.textContent = cat;
      }
      meta.appendChild(tag);

      if (item.locked && els.simulatePermissionToggle.checked) {
        const lockTag = document.createElement("span");
        lockTag.className = "tag tag-Lock";
        lockTag.textContent = "Locked";
        meta.appendChild(lockTag);
      }

      li.appendChild(meta);

      const removeBtn = document.createElement("button");
      removeBtn.type = "button";
      removeBtn.className = "remove-btn";
      removeBtn.title = "Remove from queue";
      removeBtn.textContent = "×";
      removeBtn.addEventListener("click", () => {
        state.topLevel.splice(i, 1);
        renderAll();
      });
      li.appendChild(removeBtn);

      els.sourceFileList.appendChild(li);
    }
  }

  const activeFolderNames = Object.keys(state.folders).sort();
  els.foldersHeading.textContent = state.readOnlyLocal
    ? "Existing Subdirectories (Ignored by Scanner)"
    : "Category Folders";
  els.categoryGrid.innerHTML = "";

  if (activeFolderNames.length === 0) {
    const p = document.createElement("p");
    p.className = "empty-note";
    p.textContent = "No category folders created yet.";
    els.categoryGrid.appendChild(p);
  } else {
    for (const folder of activeFolderNames) {
      const files = state.folders[folder];
      const card = document.createElement("div");
      card.className = "folder-card";

      const title = document.createElement("h3");
      title.innerHTML = `<span>${folder}/</span><span class="tag tag-${CATEGORY_ORDER.includes(folder) ? folder : "Skip"}">${files.length}</span>`;
      card.appendChild(title);

      if (files.length > 0) {
        const ul = document.createElement("ul");
        for (const fname of [...files].sort()) {
          const li = document.createElement("li");
          li.textContent = fname;
          ul.appendChild(li);
        }
        card.appendChild(ul);
      } else {
        const p = document.createElement("p");
        p.className = "empty-note";
        p.textContent = "(existing folder)";
        card.appendChild(p);
      }
      els.categoryGrid.appendChild(card);
    }
  }

  if (state.lastResult) {
    els.summaryOutput.textContent = formatSummary(state.lastResult);
    els.runStatus.textContent = state.lastResult.dryRun
      ? "Dry-run preview (no changes made)"
      : "Organization complete";
  } else {
    els.summaryOutput.textContent =
      'Click "Preview Organization (Dry-Run)" or "Organize Files" to see the formatted report.';
    els.runStatus.textContent = "Ready";
  }

  if (state.logs.length > 0) {
    els.logOutput.textContent = state.logs.join("\n");
    els.logOutput.scrollTop = els.logOutput.scrollHeight;
    els.downloadLogBtn.disabled = false;
  } else {
    els.logOutput.textContent = "No log entries yet.";
    els.downloadLogBtn.disabled = true;
  }
}

function renderRules() {
  els.rulesGrid.innerHTML = "";
  for (const [category, exts] of Object.entries(CATEGORY_EXTENSIONS)) {
    const card = document.createElement("div");
    card.className = "rule-card";
    card.innerHTML = `<strong>${category}</strong><span>${exts.join("  ")}</span>`;
    els.rulesGrid.appendChild(card);
  }
  const otherCard = document.createElement("div");
  otherCard.className = "rule-card";
  otherCard.innerHTML = `<strong>${DEFAULT_CATEGORY}</strong><span>Any unmatched or extensionless file</span>`;
  els.rulesGrid.appendChild(otherCard);
}

function loadSampleData() {
  state.folderLabel = "~/Downloads";
  state.readOnlyLocal = false;
  state.topLevel = DEFAULT_SAMPLE_TOP_LEVEL.map((f) => ({ ...f }));
  state.folders = {
    Documents: [...DEFAULT_EXISTING_FOLDERS.Documents],
    Archives: [...DEFAULT_EXISTING_FOLDERS.Archives],
  };
  state.logs = [];
  state.lastResult = null;
  els.confirmBar.classList.add("hidden");
  renderAll();
}

function addFilesByName(names) {
  for (const raw of names) {
    const clean = raw.trim();
    if (!clean) continue;
    state.topLevel.push({ name: clean, locked: false });
  }
  renderAll();
}

els.addFileForm.addEventListener("submit", (e) => {
  e.preventDefault();
  addFilesByName([els.fileNameInput.value]);
  els.fileNameInput.value = "";
});

els.skipHiddenToggle.addEventListener("change", renderAll);
els.simulatePermissionToggle.addEventListener("change", renderAll);

els.loadSampleBtn.addEventListener("click", loadSampleData);
els.clearFilesBtn.addEventListener("click", () => {
  state.topLevel = [];
  state.folders = {};
  state.lastResult = null;
  state.readOnlyLocal = false;
  state.folderLabel = "~/CustomFolder";
  els.confirmBar.classList.add("hidden");
  renderAll();
});

els.previewBtn.addEventListener("click", () => {
  els.confirmBar.classList.add("hidden");
  runOrganizer(true);
});

els.organizeBtn.addEventListener("click", () => {
  runOrganizer(true);
  const count = state.lastResult ? state.lastResult.organizedCount : 0;
  if (count === 0) return;
  els.confirmText.textContent = `Proceed with moving ${count} file(s) inside '${state.folderLabel}'?`;
  els.confirmBar.classList.remove("hidden");
});

els.confirmYesBtn.addEventListener("click", () => {
  els.confirmBar.classList.add("hidden");
  runOrganizer(false);
});

els.confirmNoBtn.addEventListener("click", () => {
  els.confirmBar.classList.add("hidden");
  pushLog("INFO", "CANCELLED", state.folderLabel, null, "User cancelled organize confirmation");
  renderAll();
});

els.downloadLogBtn.addEventListener("click", () => {
  const blob = new Blob([state.logs.join("\n") + "\n"], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "organizer.log";
  a.click();
  URL.revokeObjectURL(url);
});

els.dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  els.dropZone.classList.add("drag-over");
});

els.dropZone.addEventListener("dragleave", () => {
  els.dropZone.classList.remove("drag-over");
});

els.dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  els.dropZone.classList.remove("drag-over");
  const droppedNames = Array.from(e.dataTransfer.files || []).map((f) => f.name);
  if (droppedNames.length > 0) {
    addFilesByName(droppedNames);
  }
});

els.pickLocalFolderBtn.addEventListener("click", async () => {
  if (!window.showDirectoryPicker) {
    alert(
      "Your browser does not support the File System Access API. Try Chrome/Edge desktop, or drag & drop files directly into the preview box."
    );
    return;
  }
  try {
    const dirHandle = await window.showDirectoryPicker({ mode: "read" });
    const files = [];
    const dirs = {};
    for await (const [name, handle] of dirHandle.entries()) {
      if (handle.kind === "file") {
        files.push({ name, locked: false });
      } else if (handle.kind === "directory") {
        dirs[name] = [];
      }
    }
    state.folderLabel = dirHandle.name;
    state.readOnlyLocal = true;
    state.topLevel = files;
    state.folders = dirs;
    state.logs = [];
    state.lastResult = null;
    els.confirmBar.classList.add("hidden");
    renderAll();
    runOrganizer(true);
  } catch (err) {
    if (err && err.name !== "AbortError") {
      alert(`Could not inspect folder: ${err.message}`);
    }
  }
});

renderRules();
loadSampleData();
