const API_BASE = "http://localhost:8000/api";
let state = { students: [], courses: [], submissions: [] };

function toggleAuth(mode) {
  document.getElementById("loginForm").classList.toggle("hidden", mode === "register");
  document.getElementById("registerForm").classList.toggle("hidden", mode === "login");
  document.getElementById("authMsg").textContent = "";
}

document.getElementById("loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const res = await fetch(`${API_BASE}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      username: document.getElementById("loginUser").value,
      password: document.getElementById("loginPass").value,
    }),
  });
  const data = await res.json();
  if (!res.ok) return (document.getElementById("authMsg").textContent = data.error);
  document.getElementById("userBadge").textContent = `${data.user.name} (${data.user.role})`;
  document.getElementById("authView").classList.add("hidden");
  document.getElementById("appView").classList.remove("hidden");
  fetchData();
});

document.getElementById("registerForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const res = await fetch(`${API_BASE}/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name: document.getElementById("regName").value,
      username: document.getElementById("regUser").value,
      password: document.getElementById("regPass").value,
      role: document.getElementById("regRole").value,
    }),
  });
  const data = await res.json();
  document.getElementById("authMsg").textContent = res.ok ? "Registrasi berhasil, silakan login." : data.error;
  if (res.ok) toggleAuth("login");
});

function logout() {
  document.getElementById("appView").classList.add("hidden");
  document.getElementById("authView").classList.remove("hidden");
}

function showTab(name, btn) {
  document.querySelectorAll(".panel").forEach((el) => el.classList.add("hidden"));
  document.getElementById(`tab-${name}`).classList.remove("hidden");
  document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
  btn.classList.add("active");
}

async function fetchData() {
  const [sRes, cRes, subRes] = await Promise.all([
    fetch(`${API_BASE}/students`).then((r) => r.json()),
    fetch(`${API_BASE}/courses`).then((r) => r.json()),
    fetch(`${API_BASE}/submissions`).then((r) => r.json()),
  ]);
  state = { students: sRes.data || [], courses: cRes.data || [], submissions: subRes.data || [] };
  document.getElementById("subStudentId").innerHTML = state.students.map((s) => `<option value="${s.student_id}">${s.student_id} - ${s.name}</option>`).join("");
  document.getElementById("subCourseId").innerHTML = state.courses.map((c) => `<option value="${c.course_id}">${c.course_id} - ${c.course_name}</option>`).join("");
  renderAll();
}

function renderAll() {
  const q = (document.getElementById("searchInput").value || "").toLowerCase();
  document.getElementById("countStudents").textContent = state.students.length;
  document.getElementById("countCourses").textContent = state.courses.length;
  document.getElementById("countSubmissions").textContent = state.submissions.length;

  document.getElementById("courseList").innerHTML = state.courses
    .filter((c) => `${c.course_id} ${c.course_name}`.toLowerCase().includes(q))
    .map((c) => `<div class="card"><span class="card-label">${c.course_id} (${c.credits} SKS)</span><strong>${c.course_name}</strong><p style="font-size:12px;color:#475569">Kuota: ${c.enrolled_count}/${c.quota} | ${c.lecturer}</p></div>`)
    .join("");

  const filteredSubs = state.submissions.filter((sub) => sub.task_title.toLowerCase().includes(q));
  document.getElementById("submissionTableBody").innerHTML = filteredSubs
    .map((sub) => {
      const st = state.students.find((s) => s.student_id === sub.student_id);
      const cr = state.courses.find((c) => c.course_id === sub.course_id);
      return `<tr><td>${sub.submission_id}</td><td>${st ? st.name : sub.student_id}</td><td>${cr ? cr.course_name : sub.course_id}</td><td>${sub.task_title}</td><td><span class="badge">${sub.status}</span></td><td>${sub.score ?? "-"}</td><td><button class="btn-danger" onclick="deleteSubmission('${sub.submission_id}')">Hapus</button></td></tr>`;
    })
    .join("");

  document.getElementById("submissionDetailBody").innerHTML = filteredSubs
    .map((sub) => `<tr><td>${sub.submission_id}</td><td>${sub.student_id}</td><td>${sub.course_id}</td><td>${sub.submitted_date}</td><td><span class="badge">${sub.status}</span></td><td>${sub.score ?? "-"}</td></tr>`)
    .join("");
}

document.getElementById("submissionForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  await fetch(`${API_BASE}/submissions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      student_id: document.getElementById("subStudentId").value,
      course_id: document.getElementById("subCourseId").value,
      task_title: document.getElementById("subTitle").value,
    }),
  });
  e.target.reset();
  fetchData();
});

async function deleteSubmission(id) {
  await fetch(`${API_BASE}/submissions/${id}`, { method: "DELETE" });
  fetchData();
}
