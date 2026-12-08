const API_URL = "http://127.0.0.1:8000";

const loginForm = document.getElementById("loginForm");

if (loginForm) {

    loginForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const username =
            document.getElementById("username").value;

        const password =
            document.getElementById("password").value;

        try {

            const response = await fetch(
                `${API_URL}/login`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        username: username,
                        password: password
                    })
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Login failed");
            }

            localStorage.setItem(
                "access_token",
                data.access_token
            );

            localStorage.setItem(
                "role",
                data.role
            );

            if (data.role === "patient") {
                window.location.href = "patient.html";
            }

            else if (data.role === "doctor") {
                window.location.href = "doctor.html";
            }

        }

        catch (error) {

            document.getElementById("message").innerText =
                error.message;

        }

    });

}


// PATIENT DASHBOARD

async function loadPatient() {

    const token = localStorage.getItem("access_token");

    const response = await fetch(
        `${API_URL}/patients/me`,
        {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        }
    );

    if (response.status === 401 || response.status === 403) {
        logout();
        return;
    }

    const patient = await response.json();

    if (!response.ok) {
        alert(patient.detail || "Unable to load profile");
        return;
    }

    document.getElementById("patientDetails").innerHTML = `
        <h3>Name: ${escapeHTML(patient.full_name)}</h3>
        <p>Email: ${escapeHTML(patient.email)}</p>
        <p>Gender: ${escapeHTML(patient.gender || "")}</p>
        <p>Phone: ${escapeHTML(patient.phone || "")}</p>
        <p>Address: ${escapeHTML(patient.address || "")}</p>
    `;
}


// DOCTOR DASHBOARD

async function loadDoctor() {

    const token = localStorage.getItem("access_token");

    const headers = {
        "Authorization": `Bearer ${token}`
    };

    const response = await fetch(
        `${API_URL}/doctors/me`,
        { headers }
    );

    if (response.status === 401 || response.status === 403) {
        logout();
        return;
    }

    const doctor = await response.json();

    if (!response.ok) {
        alert(doctor.detail || "Unable to load doctor");
        return;
    }

    document.getElementById("doctorDetails").innerHTML = `
        <h3>${escapeHTML(doctor.full_name)}</h3>
        <p>Specialization: ${escapeHTML(doctor.specialization || "")}</p>
        <p>Email: ${escapeHTML(doctor.email)}</p>
    `;

    loadPatients();
}


// LOAD ALL PATIENTS FOR DOCTOR

async function loadPatients() {

    const token = localStorage.getItem("access_token");

    const response = await fetch(
        `${API_URL}/patients`,
        {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        }
    );

    if (!response.ok) {
        alert("Unable to load patients");
        return;
    }

    const patients = await response.json();

    const list = document.getElementById("patientList");

    list.innerHTML = "";

    patients.forEach(patient => {

        list.innerHTML += `
            <div>
                <h3>${escapeHTML(patient.full_name)}</h3>
                <p>Patient ID: ${patient.patient_id}</p>
                <p>Email: ${escapeHTML(patient.email)}</p>
                <p>Phone: ${escapeHTML(patient.phone || "")}</p>
                <hr>
            </div>
        `;

    });

}


// COMMON API REQUEST FUNCTION FOR CRUD

async function apiRequest(url, method = "GET", body = null) {

    const token = localStorage.getItem("access_token");

    const options = {
        method: method,
        headers: {
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json"
        }
    };

    if (body !== null) {
        options.body = JSON.stringify(body);
    }

    const response = await fetch(`${API_URL}${url}`, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Request failed");
    }

    return data;
}


// CREATE - ADD PATIENT

function showAddForm() {

    const section = document.getElementById("patientSection");

    section.innerHTML = `
        <h2>Add Patient</h2>

        <form id="addForm">
            <input id="username" placeholder="Username" required>
            <input id="email" type="email" placeholder="Email" required>
            <input id="password" type="password" placeholder="Password" required>
            <input id="full_name" placeholder="Full Name" required>
            <input id="date_of_birth" type="date">
            <input id="gender" placeholder="Gender">
            <input id="phone" placeholder="Phone">
            <textarea id="address" placeholder="Address"></textarea>

            <button type="submit">Save Patient</button>
        </form>

        <p id="message"></p>
    `;

    document.getElementById("addForm").addEventListener("submit", async function(event) {

        event.preventDefault();

        const patient = {
            username: document.getElementById("username").value,
            email: document.getElementById("email").value,
            password: document.getElementById("password").value,
            full_name: document.getElementById("full_name").value,
            date_of_birth: document.getElementById("date_of_birth").value || null,
            gender: document.getElementById("gender").value || null,
            phone: document.getElementById("phone").value || null,
            address: document.getElementById("address").value || null
        };

        try {
            await apiRequest("/patients", "POST", patient);

            document.getElementById("message").textContent =
                "Patient added successfully!";

            document.getElementById("addForm").reset();

            loadPatients();

        } catch(error) {
            document.getElementById("message").textContent = error.message;
        }

    });
}


// READ - VIEW ALL PATIENTS

async function viewPatients() {

    const section = document.getElementById("patientSection");

    try {

        const patients = await apiRequest("/patients");

        let html = `
            <h2>Patient Details</h2>

            <table border="1" cellpadding="10">
                <tr>
                    <th>ID</th>
                    <th>Username</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Phone</th>
                </tr>
        `;

        patients.forEach(patient => {

            html += `
                <tr>
                    <td>${patient.patient_id}</td>
                    <td>${escapeHTML(patient.username)}</td>
                    <td>${escapeHTML(patient.full_name)}</td>
                    <td>${escapeHTML(patient.email)}</td>
                    <td>${escapeHTML(patient.phone || "")}</td>
                </tr>
            `;

        });

        html += "</table>";

        section.innerHTML = html;

    } catch(error) {
        section.textContent = error.message;
    }
}


// UPDATE - UPDATE PATIENT

async function showUpdateForm() {

    const section = document.getElementById("patientSection");

    const id = prompt("Enter Patient ID to update:");

    if (!id || !/^\d+$/.test(id)) return;

    try {

        const patient = await apiRequest("/patients/" + id);

        section.innerHTML = `
            <h2>Update Patient Details</h2>

            <form id="updateForm">
                <input id="full_name" placeholder="Full Name" required>
                <input id="email" type="email" placeholder="Email" required>
                <input id="date_of_birth" type="date">
                <input id="gender" placeholder="Gender">
                <input id="phone" placeholder="Phone">
                <textarea id="address" placeholder="Address"></textarea>

                <button type="submit">Update Patient</button>
            </form>

            <p id="message"></p>
        `;

        document.getElementById("full_name").value = patient.full_name || "";
        document.getElementById("email").value = patient.email || "";
        document.getElementById("date_of_birth").value = patient.date_of_birth || "";
        document.getElementById("gender").value = patient.gender || "";
        document.getElementById("phone").value = patient.phone || "";
        document.getElementById("address").value = patient.address || "";

        document.getElementById("updateForm").addEventListener("submit", async function(event) {

            event.preventDefault();

            const updatedData = {
                full_name: document.getElementById("full_name").value,
                email: document.getElementById("email").value,
                date_of_birth: document.getElementById("date_of_birth").value || null,
                gender: document.getElementById("gender").value || null,
                phone: document.getElementById("phone").value || null,
                address: document.getElementById("address").value || null
            };

            try {

                await apiRequest("/patients/" + id, "PUT", updatedData);

                document.getElementById("message").textContent =
                    "Patient updated successfully!";

                loadPatients();

            } catch(error) {
                document.getElementById("message").textContent = error.message;
            }

        });

    } catch(error) {
        section.textContent = error.message;
    }
}


// DELETE - DELETE PATIENT

async function showDeleteForm() {

    const id = prompt("Enter Patient ID to delete:");

    if (!id || !/^\d+$/.test(id)) return;

    if (!confirm("Are you sure you want to delete this patient?")) return;

    try {

        const result = await apiRequest("/patients/" + id, "DELETE");

        alert(result.message || "Patient deleted successfully!");

        loadPatients();

    } catch(error) {
        alert(error.message);
    }
}



// BASIC HTML ESCAPING FOR DISPLAYED DATA

function escapeHTML(value) {

    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);

}


// LOGOUT

function logout() {

    localStorage.removeItem("access_token");
    localStorage.removeItem("role");

    window.location.href = "login.html";

}


// DASHBOARD PAGE INITIALIZATION

if (window.location.pathname.endsWith("patient.html")) {

    if (
        !localStorage.getItem("access_token") ||
        localStorage.getItem("role") !== "patient"
    ) {
        logout();
    } else {
        loadPatient();
    }

}

if (window.location.pathname.endsWith("doctor.html")) {

    if (
        !localStorage.getItem("access_token") ||
        localStorage.getItem("role") !== "doctor"
    ) {
        logout();
    } else {
        loadDoctor();
    }

}
