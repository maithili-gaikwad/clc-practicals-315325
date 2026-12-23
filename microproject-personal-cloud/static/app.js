let authToken = localStorage.getItem("cloud_token") || "";

function authHeaders() {
  return {
    "Authorization": `Bearer ${authToken}`,
    "Content-Type": "application/json"
  };
}

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function setLoggedInView(active) {
  document.getElementById("authSection").classList.toggle("hidden", active);
  document.getElementById("dashboardSection").classList.toggle("hidden", !active);
  document.getElementById("userBar").classList.toggle("hidden", !active);
}

async function refreshDashboard() {
  const meRes = await fetch("/api/me", { headers: authHeaders() });
  if (!meRes.ok) {
    authToken = "";
    localStorage.removeItem("cloud_token");
    setLoggedInView(false);
    return;
  }
  const me = await meRes.json();
  document.getElementById("welcomeUser").textContent = `Signed in as ${me.username}`;
  document.getElementById("storageUsed").textContent = `${formatBytes(me.used_bytes)} / ${formatBytes(me.quota_bytes)}`;
  document.getElementById("fileCount").textContent = me.file_count;
  const pct = Math.min(100, (me.used_bytes / me.quota_bytes) * 100);
  document.getElementById("quotaFill").style.width = `${pct.toFixed(1)}%`;

  const filesRes = await fetch("/api/files", { headers: authHeaders() });
  const filesData = await filesRes.json();
  const tbody = document.getElementById("filesBody");
  tbody.innerHTML = "";
  filesData.files.forEach(item => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${item.folder}</td>
      <td>${item.filename}</td>
      <td>v${item.version}</td>
      <td>${formatBytes(item.size_bytes)}</td>
      <td><code>${item.sha256.slice(0, 12)}</code></td>
      <td>
        <button class="btn-small" onclick="downloadFile(${item.id}, '${item.filename}')">Download</button>
        <button class="btn-small" onclick="shareFile(${item.id})">Share</button>
        <button class="btn-danger" onclick="deleteFile(${item.id})">Delete</button>
      </td>
    `;
    tbody.appendChild(tr);
  });

  const auditRes = await fetch("/api/audit", { headers: authHeaders() });
  const auditData = await auditRes.json();
  const auditList = document.getElementById("auditList");
  auditList.innerHTML = "";
  auditData.logs.forEach(entry => {
    const li = document.createElement("li");
    li.textContent = `[${entry.created_at}] ${entry.action}: ${entry.detail}`;
    auditList.appendChild(li);
  });
}

async function downloadFile(fileId, filename) {
  const res = await fetch(`/api/files/download/${fileId}`, { headers: { "Authorization": `Bearer ${authToken}` } });
  if (!res.ok) return;
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

async function shareFile(fileId) {
  const res = await fetch(`/api/files/${fileId}/share`, {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify({ ttl_hours: 24 })
  });
  const data = await res.json();
  if (res.ok) {
    const fullUrl = `${window.location.origin}${data.share_url}`;
    document.getElementById("uploadMsg").textContent = `Share link created (valid 24h): ${fullUrl}`;
    refreshDashboard();
  }
}

async function deleteFile(fileId) {
  const res = await fetch(`/api/files/${fileId}`, {
    method: "DELETE",
    headers: authHeaders()
  });
  if (res.ok) {
    refreshDashboard();
  }
}

document.getElementById("registerBtn").addEventListener("click", async () => {
  const username = document.getElementById("usernameInput").value.trim();
  const password = document.getElementById("passwordInput").value;
  const res = await fetch("/api/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password })
  });
  const data = await res.json();
  document.getElementById("authMessage").textContent = res.ok ? "Registration successful. Please click Login." : data.error;
});

document.getElementById("loginBtn").addEventListener("click", async () => {
  const username = document.getElementById("usernameInput").value.trim();
  const password = document.getElementById("passwordInput").value;
  const res = await fetch("/api/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password })
  });
  const data = await res.json();
  if (res.ok) {
    authToken = data.token;
    localStorage.setItem("cloud_token", authToken);
    setLoggedInView(true);
    refreshDashboard();
  } else {
    document.getElementById("authMessage").textContent = data.error;
  }
});

document.getElementById("logoutBtn").addEventListener("click", async () => {
  await fetch("/api/logout", { method: "POST", headers: authHeaders() });
  authToken = "";
  localStorage.removeItem("cloud_token");
  setLoggedInView(false);
});

document.getElementById("uploadForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fileEl = document.getElementById("fileInput");
  const folder = document.getElementById("folderInput").value.trim() || "root";
  const file = fileEl.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = async () => {
    const base64Data = reader.result.split(",")[1];
    const res = await fetch("/api/files/upload", {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({ filename: file.name, folder, content_base64: base64Data })
    });
    const data = await res.json();
    document.getElementById("uploadMsg").textContent = res.ok
      ? `Uploaded ${data.file.filename} (version v${data.file.version})`
      : data.error;
    fileEl.value = "";
    refreshDashboard();
  };
  reader.readAsDataURL(file);
});

if (authToken) {
  setLoggedInView(true);
  refreshDashboard();
}
