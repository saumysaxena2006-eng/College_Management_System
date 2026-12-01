/* =====================================================================
   App.js  -  JavaScript for the College Management System

   This file only does TWO things:
     1) FORM VALIDATION  (checks what the user typed before sending it)
     2) FETCH API        (talks to the FastAPI backend and shows the result)

   Every page has  <body data-page="...">  so this one file knows
   which page it is running on (see the bottom of the file).
   ===================================================================== */


/* =====================================================================
   PART 0 : SETTINGS
   ===================================================================== */

// When the website is opened from FastAPI (port 8000) we use "/api".
// If you open the HTML files from another port (e.g. VS Code Live Server)
// we call the backend directly at port 8000.
const API_URL = (window.location.port === "8000") ? "/api" : "http://127.0.0.1:8000/api";


/* =====================================================================
   PART 1 : FETCH API HELPERS
   ===================================================================== */

// Reads the error text that FastAPI sends back.
function getErrorMessage(data) {
    if (!data || !data.detail) {
        return "Something went wrong. Please try again.";
    }
    if (typeof data.detail === "string") {
        return data.detail;
    }
    if (Array.isArray(data.detail)) {
        return data.detail.map(function (item) { return item.msg; }).join(", ");
    }
    return "Something went wrong. Please try again.";
}

// One function used for EVERY call to the backend.
//   path   -> like "/students"
//   method -> "GET", "POST", "PUT" or "DELETE"
//   body   -> the data (object) to send, or null
async function apiRequest(path, method, body) {
    const headers = { "Content-Type": "application/json" };

    // JWT token saved at login is sent with every request
    const token = localStorage.getItem("cms_token");
    if (token) {
        headers["Authorization"] = "Bearer " + token;
    }

    const options = { method: method || "GET", headers: headers };
    if (body) {
        options.body = JSON.stringify(body);
    }

    let response;
    try {
        response = await fetch(API_URL + path, options);
    } catch (error) {
        throw new Error("Cannot connect to the server. Is the backend running?");
    }

    let data = null;
    try {
        data = await response.json();
    } catch (error) {
        data = null;
    }

    if (!response.ok) {
        // token missing/expired -> go back to login (but not for a wrong password)
        if (response.status === 401 && path !== "/auth/login") {
            logout();
            throw new Error("Session expired. Please login again.");
        }
        throw new Error(getErrorMessage(data));
    }
    return data;
}

// Removes the saved login and opens the login page.
function logout() {
    localStorage.removeItem("cms_token");
    localStorage.removeItem("cms_role");
    localStorage.removeItem("cms_name");
    window.location.href = "login.html";
}

// Shows a green (success) or red (error) message at the top of the page.
function showMessage(text, type) {
    const box = document.getElementById("message");
    if (!box) { return; }
    box.textContent = text;
    box.className = (type === "success") ? "message success" : "message error-box";
    window.scrollTo(0, 0);
}

function clearMessage() {
    const box = document.getElementById("message");
    if (box) {
        box.textContent = "";
        box.className = "message";
    }
}

// Makes text safe before putting it inside table HTML.
function escapeHtml(value) {
    return String(value)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

// Only lets a logged-in user of the right role stay on a page.
function requireLogin(role) {
    const token = localStorage.getItem("cms_token");
    if (!token || localStorage.getItem("cms_role") !== role) {
        window.location.href = "login.html";
        return false;
    }
    return true;
}


/* =====================================================================
   PART 2 : FORM VALIDATION HELPERS
   ===================================================================== */

function getValue(id) {
    return document.getElementById(id).value.trim();
}

// Writes a red error text under a field (the <span id="fieldId-error">)
function setError(id, text) {
    const span = document.getElementById(id + "-error");
    if (span) { span.textContent = text; }
}

function clearErrors() {
    document.querySelectorAll(".error").forEach(function (span) {
        span.textContent = "";
    });
}

// true if the text is a whole number (like 40) - optional sign not allowed
function isWholeNumber(text) {
    return /^[0-9]+$/.test(text);
}

// true if the text is a number like 78 or 78.5
function isDecimalNumber(text) {
    return /^[0-9]+(\.[0-9]+)?$/.test(text);
}


/* =====================================================================
   PART 3 : FORM VALIDATION (one function per form)
   Each one returns true when everything is correct, otherwise false.
   ===================================================================== */

function validateLoginForm() {
    clearErrors();
    let ok = true;

    if (getValue("username").length < 3) {
        setError("username", "Username must be at least 3 characters");
        ok = false;
    }
    if (document.getElementById("password").value.length < 6) {
        setError("password", "Password must be at least 6 characters");
        ok = false;
    }
    if (!document.querySelector('input[name="role"]:checked')) {
        setError("role", "Please choose Student or Admin");
        ok = false;
    }
    return ok;
}

function validateRegisterForm() {
    // same rules as the admin "Add Student" form, plus "confirm password"
    let ok = validateStudentForm(false);

    const password = document.getElementById("password").value;
    const confirm = document.getElementById("confirm_password").value;
    if (confirm === "") {
        setError("confirm_password", "Please type the password again");
        ok = false;
    } else if (confirm !== password) {
        setError("confirm_password", "Passwords do not match");
        ok = false;
    }
    return ok;
}

function validateStudentForm(isEdit) {
    clearErrors();
    let ok = true;

    // roll number cannot be changed while editing, so it is checked only for a new student
    if (!isEdit && !/^[A-Za-z0-9]{3,20}$/.test(getValue("roll_no"))) {
        setError("roll_no", "3 to 20 letters or numbers, no spaces");
        ok = false;
    }
    if (!/^[A-Za-z][A-Za-z .'-]{1,99}$/.test(getValue("name"))) {
        setError("name", "Enter a valid name (letters only, at least 2)");
        ok = false;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(getValue("email"))) {
        setError("email", "Enter a valid email like name@example.com");
        ok = false;
    }
    if (!/^[0-9]{10}$/.test(getValue("phone"))) {
        setError("phone", "Phone number must be exactly 10 digits");
        ok = false;
    }
    if (getValue("semester") === "") {
        setError("semester", "Please select a semester");
        ok = false;
    }

    const password = document.getElementById("password").value;
    if (!isEdit && password.length < 6) {
        setError("password", "Password must be at least 6 characters");
        ok = false;
    }
    if (isEdit && password !== "" && password.length < 6) {
        setError("password", "New password must be at least 6 characters");
        ok = false;
    }
    return ok;
}

function validateMarkForm() {
    clearErrors();
    let ok = true;

    if (getValue("student_id") === "") {
        setError("student_id", "Please select a student");
        ok = false;
    }
    if (getValue("subject").length < 2) {
        setError("subject", "Enter the subject name");
        ok = false;
    }
    if (getValue("semester") === "") {
        setError("semester", "Please select a semester");
        ok = false;
    }

    const maxText = getValue("max_marks");
    const obtainedText = getValue("marks_obtained");
    let maxOk = true;

    if (!isWholeNumber(maxText) || Number(maxText) < 1 || Number(maxText) > 1000) {
        setError("max_marks", "Enter a whole number from 1 to 1000");
        maxOk = false;
        ok = false;
    }
    if (!isDecimalNumber(obtainedText)) {
        setError("marks_obtained", "Enter marks as a number (0 or more)");
        ok = false;
    } else if (maxOk && Number(obtainedText) > Number(maxText)) {
        setError("marks_obtained", "Marks cannot be more than maximum marks");
        ok = false;
    }
    return ok;
}

function validateAttendanceForm() {
    clearErrors();
    let ok = true;

    if (getValue("student_id") === "") {
        setError("student_id", "Please select a student");
        ok = false;
    }
    if (getValue("subject").length < 2) {
        setError("subject", "Enter the subject name");
        ok = false;
    }

    const totalText = getValue("total_classes");
    const attendedText = getValue("attended_classes");
    let totalOk = true;

    if (!isWholeNumber(totalText) || Number(totalText) < 1 || Number(totalText) > 1000) {
        setError("total_classes", "Enter a whole number from 1 to 1000");
        totalOk = false;
        ok = false;
    }
    if (!isWholeNumber(attendedText)) {
        setError("attended_classes", "Enter a whole number (0 or more)");
        ok = false;
    } else if (totalOk && Number(attendedText) > Number(totalText)) {
        setError("attended_classes", "Attended classes cannot be more than total classes");
        ok = false;
    }
    return ok;
}


/* =====================================================================
   PART 4 : PAGE CODE  (validate -> fetch -> show the result)
   ===================================================================== */

/* ---------- Login page ---------- */
function initLoginPage() {
    document.getElementById("login-form").addEventListener("submit", handleLogin);
}

async function handleLogin(event) {
    event.preventDefault();
    clearMessage();
    if (!validateLoginForm()) { return; }

    const loginData = {
        username: getValue("username"),
        password: document.getElementById("password").value,
        role: document.querySelector('input[name="role"]:checked').value
    };

    try {
        const result = await apiRequest("/auth/login", "POST", loginData);

        // keep the JWT token in the browser
        localStorage.setItem("cms_token", result.access_token);
        localStorage.setItem("cms_role", result.role);
        localStorage.setItem("cms_name", result.name);

        window.location.href = (result.role === "admin") ? "admin.html" : "student.html";
    } catch (error) {
        showMessage(error.message, "error");
    }
}


/* ---------- Register page ---------- */
function initRegisterPage() {
    document.getElementById("register-form").addEventListener("submit", handleRegister);
}

async function handleRegister(event) {
    event.preventDefault();
    clearMessage();
    if (!validateRegisterForm()) { return; }

    const data = {
        roll_no: getValue("roll_no"),
        name: getValue("name"),
        email: getValue("email"),
        phone: getValue("phone"),
        semester: Number(getValue("semester")),
        password: document.getElementById("password").value
    };

    try {
        await apiRequest("/auth/register", "POST", data);
        document.getElementById("register-form").reset();
        showMessage("Registration successful! Taking you to the login page...", "success");
        setTimeout(function () { window.location.href = "login.html"; }, 1800);
    } catch (error) {
        showMessage(error.message, "error");
    }
}


/* ---------- Things every dashboard page needs ---------- */
function setupDashboardTop() {
    const nameBox = document.getElementById("welcome-name");
    if (nameBox) { nameBox.textContent = localStorage.getItem("cms_name") || ""; }

    const logoutButton = document.getElementById("logout-btn");
    if (logoutButton) { logoutButton.addEventListener("click", logout); }
}

// Fills the "Select student" drop-downs (form + filter) on the marks / attendance pages
async function loadStudentOptions() {
    const students = await apiRequest("/students", "GET");
    let options = "";
    students.forEach(function (s) {
        options += '<option value="' + s.id + '">' + escapeHtml(s.roll_no) + " - " + escapeHtml(s.name) + "</option>";
    });
    document.getElementById("student_id").innerHTML = '<option value="">Select student</option>' + options;
    document.getElementById("filter-student").innerHTML = '<option value="">All students</option>' + options;
}


/* ---------- Admin: Students page ---------- */
function initStudentsPage() {
    document.getElementById("student-form").addEventListener("submit", handleStudentSubmit);
    document.getElementById("cancel-btn").addEventListener("click", resetStudentForm);
    document.getElementById("search").addEventListener("keyup", loadStudents);
    loadStudents();
}

async function loadStudents() {
    let path = "/students";
    const search = getValue("search");
    if (search !== "") {
        path += "?search=" + encodeURIComponent(search);
    }
    try {
        const students = await apiRequest(path, "GET");
        showStudents(students);
    } catch (error) {
        showMessage(error.message, "error");
    }
}

function showStudents(students) {
    const body = document.getElementById("students-body");
    if (students.length === 0) {
        body.innerHTML = '<tr><td colspan="7" class="empty">No students found.</td></tr>';
        return;
    }
    let rows = "";
    students.forEach(function (s) {
        rows += "<tr>" +
            "<td>" + escapeHtml(s.roll_no) + "</td>" +
            "<td>" + escapeHtml(s.name) + "</td>" +
            "<td>" + escapeHtml(s.email) + "</td>" +
            "<td>" + escapeHtml(s.phone) + "</td>" +
            "<td>" + escapeHtml(s.department) + "</td>" +
            "<td>" + s.semester + "</td>" +
            '<td class="actions">' +
            '<button type="button" class="btn btn-small btn-edit" onclick="startEditStudent(' + s.id + ')">Edit</button> ' +
            '<button type="button" class="btn btn-small btn-delete" onclick="removeStudent(' + s.id + ')">Delete</button>' +
            "</td></tr>";
    });
    body.innerHTML = rows;
}

async function handleStudentSubmit(event) {
    event.preventDefault();
    clearMessage();

    const id = document.getElementById("student-id").value;
    const isEdit = (id !== "");
    if (!validateStudentForm(isEdit)) { return; }

    const data = {
        name: getValue("name"),
        email: getValue("email"),
        phone: getValue("phone"),
        semester: Number(getValue("semester"))
    };
    const password = document.getElementById("password").value;

    try {
        if (isEdit) {
            if (password !== "") { data.password = password; }
            await apiRequest("/students/" + id, "PUT", data);
            showMessage("Student updated successfully", "success");
        } else {
            data.roll_no = getValue("roll_no");
            data.password = password;
            await apiRequest("/students", "POST", data);
            showMessage("Student added successfully", "success");
        }
        resetStudentForm();
        loadStudents();
    } catch (error) {
        showMessage(error.message, "error");
    }
}

async function startEditStudent(id) {
    clearMessage();
    try {
        const s = await apiRequest("/students/" + id, "GET");

        document.getElementById("student-id").value = s.id;
        document.getElementById("roll_no").value = s.roll_no;
        document.getElementById("roll_no").readOnly = true;      // roll number cannot change
        document.getElementById("name").value = s.name;
        document.getElementById("email").value = s.email;
        document.getElementById("phone").value = s.phone;
        document.getElementById("semester").value = s.semester;
        document.getElementById("password").value = "";

        document.getElementById("form-title").textContent = "Edit Student";
        document.getElementById("save-btn").textContent = "Update Student";
        clearErrors();
        window.scrollTo(0, 0);
    } catch (error) {
        showMessage(error.message, "error");
    }
}

async function removeStudent(id) {
    if (!confirm("Delete this student? Their marks and attendance will also be deleted.")) { return; }
    clearMessage();
    try {
        await apiRequest("/students/" + id, "DELETE");
        showMessage("Student deleted successfully", "success");
        loadStudents();
    } catch (error) {
        showMessage(error.message, "error");
    }
}

function resetStudentForm() {
    document.getElementById("student-form").reset();
    document.getElementById("student-id").value = "";
    document.getElementById("roll_no").readOnly = false;
    document.getElementById("form-title").textContent = "Add New Student (Department: CSE)";
    document.getElementById("save-btn").textContent = "Add Student";
    clearErrors();
}


/* ---------- Admin: Marks page ---------- */
let marksList = [];   // keeps the loaded rows so "Edit" can fill the form

async function initMarksPage() {
    document.getElementById("mark-form").addEventListener("submit", handleMarkSubmit);
    document.getElementById("cancel-btn").addEventListener("click", resetMarkForm);
    document.getElementById("filter-student").addEventListener("change", loadMarks);
    try {
        await loadStudentOptions();
    } catch (error) {
        showMessage(error.message, "error");
    }
    loadMarks();
}

async function loadMarks() {
    let path = "/marks";
    const studentId = getValue("filter-student");
    if (studentId !== "") {
        path += "?student_id=" + studentId;
    }
    try {
        marksList = await apiRequest(path, "GET");
        showMarks(marksList);
    } catch (error) {
        showMessage(error.message, "error");
    }
}

function showMarks(marks) {
    const body = document.getElementById("marks-body");
    if (marks.length === 0) {
        body.innerHTML = '<tr><td colspan="9" class="empty">No marks added yet.</td></tr>';
        return;
    }
    let rows = "";
    marks.forEach(function (m) {
        rows += "<tr>" +
            "<td>" + escapeHtml(m.roll_no) + "</td>" +
            "<td>" + escapeHtml(m.student_name) + "</td>" +
            "<td>" + escapeHtml(m.subject) + "</td>" +
            "<td>" + m.semester + "</td>" +
            "<td>" + m.marks_obtained + "</td>" +
            "<td>" + m.max_marks + "</td>" +
            "<td>" + m.percentage + "%</td>" +
            '<td><span class="badge badge-' + m.result.toLowerCase() + '">' + m.result + "</span></td>" +
            '<td class="actions">' +
            '<button type="button" class="btn btn-small btn-edit" onclick="startEditMark(' + m.id + ')">Edit</button> ' +
            '<button type="button" class="btn btn-small btn-delete" onclick="removeMark(' + m.id + ')">Delete</button>' +
            "</td></tr>";
    });
    body.innerHTML = rows;
}

async function handleMarkSubmit(event) {
    event.preventDefault();
    clearMessage();
    if (!validateMarkForm()) { return; }

    const id = document.getElementById("mark-id").value;
    const data = {
        student_id: Number(getValue("student_id")),
        subject: getValue("subject"),
        semester: Number(getValue("semester")),
        marks_obtained: Number(getValue("marks_obtained")),
        max_marks: Number(getValue("max_marks"))
    };

    try {
        if (id !== "") {
            await apiRequest("/marks/" + id, "PUT", data);
            showMessage("Marks updated successfully", "success");
            resetMarkForm();
        } else {
            await apiRequest("/marks", "POST", data);
            showMessage("Marks added successfully", "success");
            resetMarkForm();
            // keep the same student + semester selected so the next subject is quick to add
            document.getElementById("student_id").value = data.student_id;
            document.getElementById("semester").value = data.semester;
        }
        loadMarks();
    } catch (error) {
        showMessage(error.message, "error");
    }
}

function startEditMark(id) {
    clearMessage();
    const m = marksList.find(function (item) { return item.id === id; });
    if (!m) { return; }

    document.getElementById("mark-id").value = m.id;
    document.getElementById("student_id").value = m.student_id;
    document.getElementById("subject").value = m.subject;
    document.getElementById("semester").value = m.semester;
    document.getElementById("marks_obtained").value = m.marks_obtained;
    document.getElementById("max_marks").value = m.max_marks;

    document.getElementById("form-title").textContent = "Edit Marks";
    document.getElementById("save-btn").textContent = "Update Marks";
    clearErrors();
    window.scrollTo(0, 0);
}

async function removeMark(id) {
    if (!confirm("Delete this marks record?")) { return; }
    clearMessage();
    try {
        await apiRequest("/marks/" + id, "DELETE");
        showMessage("Marks deleted successfully", "success");
        loadMarks();
    } catch (error) {
        showMessage(error.message, "error");
    }
}

function resetMarkForm() {
    document.getElementById("mark-form").reset();
    document.getElementById("mark-id").value = "";
    document.getElementById("max_marks").value = "100";
    document.getElementById("form-title").textContent = "Add Marks";
    document.getElementById("save-btn").textContent = "Add Marks";
    clearErrors();
}


/* ---------- Admin: Attendance page ---------- */
let attendanceList = [];   // keeps the loaded rows so "Edit" can fill the form

async function initAttendancePage() {
    document.getElementById("attendance-form").addEventListener("submit", handleAttendanceSubmit);
    document.getElementById("cancel-btn").addEventListener("click", resetAttendanceForm);
    document.getElementById("filter-student").addEventListener("change", loadAttendance);
    try {
        await loadStudentOptions();
    } catch (error) {
        showMessage(error.message, "error");
    }
    loadAttendance();
}

async function loadAttendance() {
    let path = "/attendance";
    const studentId = getValue("filter-student");
    if (studentId !== "") {
        path += "?student_id=" + studentId;
    }
    try {
        attendanceList = await apiRequest(path, "GET");
        showAttendance(attendanceList);
    } catch (error) {
        showMessage(error.message, "error");
    }
}

// the little coloured bar + percentage used in attendance tables
function attendanceBar(percentage, status) {
    const lowClass = (status === "Low") ? " low" : "";
    return '<span class="bar"><span class="bar-fill' + lowClass + '" style="width:' + percentage + '%"></span></span>' + percentage + "%";
}

function showAttendance(items) {
    const body = document.getElementById("attendance-body");
    if (items.length === 0) {
        body.innerHTML = '<tr><td colspan="8" class="empty">No attendance added yet.</td></tr>';
        return;
    }
    let rows = "";
    items.forEach(function (a) {
        rows += "<tr>" +
            "<td>" + escapeHtml(a.roll_no) + "</td>" +
            "<td>" + escapeHtml(a.student_name) + "</td>" +
            "<td>" + escapeHtml(a.subject) + "</td>" +
            "<td>" + a.attended_classes + "</td>" +
            "<td>" + a.total_classes + "</td>" +
            "<td>" + attendanceBar(a.percentage, a.status) + "</td>" +
            '<td><span class="badge badge-' + a.status.toLowerCase() + '">' + a.status + "</span></td>" +
            '<td class="actions">' +
            '<button type="button" class="btn btn-small btn-edit" onclick="startEditAttendance(' + a.id + ')">Edit</button> ' +
            '<button type="button" class="btn btn-small btn-delete" onclick="removeAttendance(' + a.id + ')">Delete</button>' +
            "</td></tr>";
    });
    body.innerHTML = rows;
}

async function handleAttendanceSubmit(event) {
    event.preventDefault();
    clearMessage();
    if (!validateAttendanceForm()) { return; }

    const id = document.getElementById("attendance-id").value;
    const data = {
        student_id: Number(getValue("student_id")),
        subject: getValue("subject"),
        total_classes: Number(getValue("total_classes")),
        attended_classes: Number(getValue("attended_classes"))
    };

    try {
        if (id !== "") {
            await apiRequest("/attendance/" + id, "PUT", data);
            showMessage("Attendance updated successfully", "success");
            resetAttendanceForm();
        } else {
            await apiRequest("/attendance", "POST", data);
            showMessage("Attendance added successfully", "success");
            resetAttendanceForm();
            // keep the same student selected so the next subject is quick to add
            document.getElementById("student_id").value = data.student_id;
        }
        loadAttendance();
    } catch (error) {
        showMessage(error.message, "error");
    }
}

function startEditAttendance(id) {
    clearMessage();
    const a = attendanceList.find(function (item) { return item.id === id; });
    if (!a) { return; }

    document.getElementById("attendance-id").value = a.id;
    document.getElementById("student_id").value = a.student_id;
    document.getElementById("subject").value = a.subject;
    document.getElementById("total_classes").value = a.total_classes;
    document.getElementById("attended_classes").value = a.attended_classes;

    document.getElementById("form-title").textContent = "Edit Attendance";
    document.getElementById("save-btn").textContent = "Update Attendance";
    clearErrors();
    window.scrollTo(0, 0);
}

async function removeAttendance(id) {
    if (!confirm("Delete this attendance record?")) { return; }
    clearMessage();
    try {
        await apiRequest("/attendance/" + id, "DELETE");
        showMessage("Attendance deleted successfully", "success");
        loadAttendance();
    } catch (error) {
        showMessage(error.message, "error");
    }
}

function resetAttendanceForm() {
    document.getElementById("attendance-form").reset();
    document.getElementById("attendance-id").value = "";
    document.getElementById("form-title").textContent = "Add Attendance";
    document.getElementById("save-btn").textContent = "Add Attendance";
    clearErrors();
}


/* ---------- Student dashboard ---------- */
async function initStudentPage() {
    try {
        // fetch everything at the same time
        const results = await Promise.all([
            apiRequest("/students/me", "GET"),
            apiRequest("/students/me/summary", "GET"),
            apiRequest("/marks/me", "GET"),
            apiRequest("/attendance/me", "GET")
        ]);
        const profile = results[0];
        const summary = results[1];

        document.getElementById("p-roll").textContent = profile.roll_no;
        document.getElementById("p-name").textContent = profile.name;
        document.getElementById("p-email").textContent = profile.email;
        document.getElementById("p-phone").textContent = profile.phone;
        document.getElementById("p-dept").textContent = profile.department;
        document.getElementById("p-sem").textContent = profile.semester;

        document.getElementById("s-subjects").textContent = summary.total_subjects;
        document.getElementById("s-marks").textContent = summary.total_obtained + " / " + summary.total_max;
        document.getElementById("s-percentage").textContent = summary.overall_percentage + "%";
        document.getElementById("s-attendance").textContent = summary.overall_attendance + "%";

        showStudentMarks(results[2]);
        showStudentAttendance(results[3]);
    } catch (error) {
        showMessage(error.message, "error");
    }
}

function showStudentMarks(marks) {
    const body = document.getElementById("marks-body");
    if (marks.length === 0) {
        body.innerHTML = '<tr><td colspan="6" class="empty">Your marks have not been added yet.</td></tr>';
        return;
    }
    let rows = "";
    marks.forEach(function (m) {
        rows += "<tr>" +
            "<td>" + escapeHtml(m.subject) + "</td>" +
            "<td>" + m.semester + "</td>" +
            "<td>" + m.marks_obtained + "</td>" +
            "<td>" + m.max_marks + "</td>" +
            "<td>" + m.percentage + "%</td>" +
            '<td><span class="badge badge-' + m.result.toLowerCase() + '">' + m.result + "</span></td>" +
            "</tr>";
    });
    body.innerHTML = rows;
}

function showStudentAttendance(items) {
    const body = document.getElementById("attendance-body");
    if (items.length === 0) {
        body.innerHTML = '<tr><td colspan="5" class="empty">Your attendance has not been added yet.</td></tr>';
        return;
    }
    let rows = "";
    items.forEach(function (a) {
        rows += "<tr>" +
            "<td>" + escapeHtml(a.subject) + "</td>" +
            "<td>" + a.attended_classes + "</td>" +
            "<td>" + a.total_classes + "</td>" +
            "<td>" + attendanceBar(a.percentage, a.status) + "</td>" +
            '<td><span class="badge badge-' + a.status.toLowerCase() + '">' + a.status + "</span></td>" +
            "</tr>";
    });
    body.innerHTML = rows;
}


/* =====================================================================
   PART 5 : START THE RIGHT CODE FOR THE CURRENT PAGE
   ===================================================================== */
document.addEventListener("DOMContentLoaded", function () {
    const page = document.body.dataset.page;

    if (page === "login") {
        initLoginPage();
        return;
    }

    if (page === "register") {
        initRegisterPage();
        return;
    }

    // every other page is a dashboard -> check login first
    const role = (page === "student") ? "student" : "admin";
    if (!requireLogin(role)) { return; }
    setupDashboardTop();

    if (page === "admin-students") { initStudentsPage(); }
    if (page === "admin-marks") { initMarksPage(); }
    if (page === "admin-attendance") { initAttendancePage(); }
    if (page === "student") { initStudentPage(); }
});
