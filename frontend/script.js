// ==========================================
// LOGIN / SIGNUP
// ==========================================

function showSignup() {

    document
        .getElementById("login-section")
        .classList.add("hidden");

    document
        .getElementById("signup-section")
        .classList.remove("hidden");
}


function showLogin() {

    document
        .getElementById("signup-section")
        .classList.add("hidden");

    document
        .getElementById("login-section")
        .classList.remove("hidden");
}


// ==========================================
// SIGNUP
// ==========================================

function signupUser() {

    const name =
        document.getElementById("signup-name").value.trim();

    const email =
        document.getElementById("signup-email").value.trim();

    const password =
        document.getElementById("signup-password").value;

    const role =
        document.getElementById("signup-role").value;


    if (!name || !email || !password) {

        alert("Please fill in all fields.");

        return;
    }


    if (password.length < 6) {

        alert("Password must contain at least 6 characters.");

        return;
    }


    const user = {

        name: name,

        email: email,

        password: password,

        role: role

    };


    localStorage.setItem(
        "hospitalUser",
        JSON.stringify(user)
    );


    alert(
        "Account created successfully! Please login."
    );


    // Clear fields

    document.getElementById("signup-name").value = "";

    document.getElementById("signup-email").value = "";

    document.getElementById("signup-password").value = "";


    showLogin();
}


// ==========================================
// LOGIN
// ==========================================

function loginUser() {

    const email =
        document.getElementById("login-email").value.trim();

    const password =
        document.getElementById("login-password").value;


    if (!email || !password) {

        alert("Please enter email and password.");

        return;
    }


    const storedUser =
        localStorage.getItem("hospitalUser");


    if (!storedUser) {

        alert(
            "No account found. Please create an account first."
        );

        return;
    }


    const user =
        JSON.parse(storedUser);


    if (
        email !== user.email ||
        password !== user.password
    ) {

        alert(
            "Incorrect email or password."
        );

        return;
    }


    // Hide login

    document
        .getElementById("login-section")
        .classList.add("hidden");


    // Show role selection

    document
        .getElementById("role-selection")
        .classList.remove("hidden");


    alert(
        "Login successful! Welcome " + user.name + "!"
    );
}


// ==========================================
// LOGOUT
// ==========================================

function logoutUser() {

    document
        .getElementById("role-selection")
        .classList.add("hidden");

    document
        .getElementById("patient-section")
        .classList.add("hidden");

    document
        .getElementById("staff-section")
        .classList.add("hidden");

    document
        .getElementById("login-section")
        .classList.remove("hidden");


    document.getElementById("login-email").value = "";

    document.getElementById("login-password").value = "";
}


// ==========================================
// ROLE SELECTION
// ==========================================

function selectPatient() {

    document
        .getElementById("role-selection")
        .classList.add("hidden");

    document
        .getElementById("patient-section")
        .classList.remove("hidden");
}


function selectStaff() {

    document
        .getElementById("role-selection")
        .classList.add("hidden");

    document
        .getElementById("staff-section")
        .classList.remove("hidden");

    // Load dashboard automatically

    loadAllQueues();
}


// ==========================================
// BACK BUTTON
// ==========================================

function goBack() {

    document
        .getElementById("patient-section")
        .classList.add("hidden");

    document
        .getElementById("staff-section")
        .classList.add("hidden");

    document
        .getElementById("role-selection")
        .classList.remove("hidden");
}


// ==========================================
// STAFF — UPDATE QUEUE
// ==========================================

async function updateQueue() {

    const department =
        document.getElementById(
            "staff-department"
        ).value;


    const patientsWaiting =
        parseInt(
            document.getElementById(
                "patients-waiting"
            ).value
        );


    const doctorsAvailable =
        parseInt(
            document.getElementById(
                "doctors-available"
            ).value
        );


    const emergencyCases =
        parseInt(
            document.getElementById(
                "emergency-cases"
            ).value
        );


    const consultationTime =
        parseInt(
            document.getElementById(
                "consultation-time"
            ).value
        );


    if (
        isNaN(patientsWaiting) ||
        isNaN(doctorsAvailable) ||
        isNaN(emergencyCases) ||
        isNaN(consultationTime)
    ) {

        alert("Please enter valid numbers.");

        return;
    }


    const queueData = {

        department: department,

        patients_waiting: patientsWaiting,

        doctors_available: doctorsAvailable,

        emergency_cases: emergencyCases,

        avg_consultation_time:
            consultationTime

    };


    try {

        const response =
            await fetch(
                "http://127.0.0.1:8000/update-queue",
                {

                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body:
                        JSON.stringify(queueData)

                }
            );


        if (!response.ok) {

            throw new Error(
                "Unable to update queue."
            );
        }


        const result =
            await response.json();


        console.log(
            "Queue updated:",
            result
        );


        document
            .getElementById("update-message")
            .classList.remove("hidden");


        // Refresh dashboard

        loadAllQueues();


    } catch (error) {

        console.error(error);

        alert(
            "Unable to connect to the hospital server.\n\n" +
            "Please make sure FastAPI is running."
        );
    }
}


// ==========================================
// LOAD ALL QUEUES
// ==========================================

async function loadAllQueues() {

    const dashboard =
        document.getElementById(
            "queue-dashboard"
        );


    if (!dashboard) {
        return;
    }


    dashboard.innerHTML =
        "<div class='dashboard-loading'>" +
        "🔄 Loading hospital queue information..." +
        "</div>";


    try {

        const response =
            await fetch(
                "http://127.0.0.1:8000/all-queues"
            );


        if (!response.ok) {

            throw new Error(
                "Unable to load queues."
            );
        }


        const result =
            await response.json();


        const departments =
            result.departments;


        let totalPatients = 0;

        let totalDoctors = 0;

        let totalEmergency = 0;


        let dashboardHTML = "";


        for (
            const department in departments
        ) {

            const queue =
                departments[department];


            totalPatients +=
                queue.patients_waiting;


            totalDoctors +=
                queue.doctors_available;


            totalEmergency +=
                queue.emergency_cases;


            // Get prediction

            let waitingTime = 0;

            let queueStatus = "UNKNOWN";


            try {

                const predictionResponse =
                    await fetch(
                        "http://127.0.0.1:8000/predict",
                        {

                            method: "POST",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body:
                                JSON.stringify({

                                    day_of_week:
                                        "Monday",

                                    hour: 10,

                                    department:
                                        department

                                })

                        }
                    );


                const prediction =
                    await predictionResponse.json();


                waitingTime =
                    Math.round(
                        prediction.predicted_waiting_time
                    );


                queueStatus =
                    prediction.queue_status;

            } catch (error) {

                console.error(
                    "Prediction error:",
                    error
                );
            }


            let statusIcon = "⚪";


            if (queueStatus === "LOW") {

                statusIcon = "🟢";

            } else if (
                queueStatus === "MODERATE"
            ) {

                statusIcon = "🟡";

            } else if (
                queueStatus === "HIGH"
            ) {

                statusIcon = "🔴";
            }


            dashboardHTML += `

                <div class="queue-card">

                    <h3>
                        🏥 ${department}
                    </h3>

                    <p>
                        👥 Patients Waiting:
                        <strong>
                            ${queue.patients_waiting}
                        </strong>
                    </p>

                    <p>
                        👨‍⚕️ Doctors Available:
                        <strong>
                            ${queue.doctors_available}
                        </strong>
                    </p>

                    <p>
                        🚨 Emergency Cases:
                        <strong>
                            ${queue.emergency_cases}
                        </strong>
                    </p>

                    <p>
                        🕐 Consultation Time:
                        <strong>
                            ${queue.avg_consultation_time}
                            minutes
                        </strong>
                    </p>

                    <hr>

                    <p>
                        🕐 Predicted Waiting Time
                    </p>

                    <div class="dashboard-waiting-time">
                        <strong>
                            ${waitingTime} minutes
                        </strong>
                    </div>

                    <div class="dashboard-status">
                        ${statusIcon} ${queueStatus} QUEUE
                    </div>

                </div>

            `;
        }


        dashboard.innerHTML = `

            <div class="dashboard-summary">

                <div class="summary-card">

                    <div class="summary-icon">
                        👥
                    </div>

                    <div>
                        <p>
                            Total Patients Waiting
                        </p>

                        <strong>
                            ${totalPatients}
                        </strong>
                    </div>

                </div>


                <div class="summary-card">

                    <div class="summary-icon">
                        👨‍⚕️
                    </div>

                    <div>
                        <p>
                            Doctors Available
                        </p>

                        <strong>
                            ${totalDoctors}
                        </strong>
                    </div>

                </div>


                <div class="summary-card">

                    <div class="summary-icon">
                        🚨
                    </div>

                    <div>
                        <p>
                            Emergency Cases
                        </p>

                        <strong>
                            ${totalEmergency}
                        </strong>
                    </div>

                </div>

            </div>


            <div class="queue-cards">

                ${dashboardHTML}

            </div>

        `;
    }


    catch (error) {

        console.error(
            "Dashboard error:",
            error
        );


        dashboard.innerHTML = `

            <div class="error-box">

                ❌ Unable to load queue information.

                <br><br>

                Please make sure FastAPI is running.

            </div>

        `;
    }
}


// ==========================================
// PATIENT — CHECK WAITING TIME
// ==========================================

async function checkWaitingTime() {

    const department =
        document.getElementById(
            "patient-department"
        ).value;


    const hour =
        parseInt(
            document.getElementById(
                "patient-hour"
            ).value
        );


    if (
        isNaN(hour) ||
        hour < 8 ||
        hour > 19
    ) {

        alert(
            "Please enter a valid hour between 8 and 19."
        );

        return;
    }


    const requestData = {

        day_of_week: "Monday",

        hour: hour,

        department: department

    };


    console.log(
        "Sending prediction data:",
        requestData
    );


    try {

        const response =
            await fetch(
                "http://127.0.0.1:8000/predict",
                {

                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify(
                            requestData
                        )

                }
            );


        if (!response.ok) {

            throw new Error(
                "Prediction server returned an error."
            );
        }


        const result =
            await response.json();


        console.log(
            "Prediction received:",
            result
        );


        const waitingTime =
            Math.round(
                result.predicted_waiting_time
            );


        document
            .getElementById(
                "prediction-result"
            )
            .classList.remove("hidden");


        document
            .getElementById(
                "waiting-time"
            )
            .textContent =
                waitingTime +
                " minutes";


        let statusText;


        if (waitingTime <= 30) {

            statusText =
                "🟢 LOW QUEUE";

        } else if (waitingTime <= 60) {

            statusText =
                "🟡 MODERATE QUEUE";

        } else {

            statusText =
                "🔴 HIGH QUEUE";
        }


        document
            .getElementById(
                "queue-status"
            )
            .textContent =
                statusText;


    } catch (error) {

        console.error(
            "Prediction error:",
            error
        );


        alert(
            "Unable to connect to the hospital prediction server.\n\n" +
            "Please make sure FastAPI is running."
        );
    }
}