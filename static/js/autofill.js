document.getElementById("uploadForm").addEventListener("submit", async function (e) {
    e.preventDefault();

    const formData = new FormData();
    const fileInput = document.getElementById("file");

    formData.append("file", fileInput.files[0]);

    const response = await fetch("/upload", {
        method: "POST",
        body: formData
    });

    const data = await response.json();

    if (data.error) {
        alert(data.error);
        return;
    }

    fillField("name", data.name);
    fillField("email", data.email);
    fillField("phone", data.phone);
    fillField("college", data.college);
});


function fillField(fieldId, fieldData) {
    const input = document.getElementById(fieldId);
    const confSpan = document.getElementById(fieldId + "_conf");

    input.value = fieldData.value;
    confSpan.innerText = `(${fieldData.confidence}%)`;

    if (fieldData.confidence < 70) {
        input.classList.add("low-confidence");
    } else {
        input.classList.remove("low-confidence");
    }
}
document.getElementById("confirmBtn").addEventListener("click", async function () {

    const structuredData = {
        name: {
            value: document.getElementById("name").value,
            confidence: parseInt(document.getElementById("name_conf").innerText.replace(/\D/g,'')) || 0
        },
        email: {
            value: document.getElementById("email").value,
            confidence: parseInt(document.getElementById("email_conf").innerText.replace(/\D/g,'')) || 0
        },
        phone: {
            value: document.getElementById("phone").value,
            confidence: parseInt(document.getElementById("phone_conf").innerText.replace(/\D/g,'')) || 0
        },
        college: {
            value: document.getElementById("college").value,
            confidence: parseInt(document.getElementById("college_conf").innerText.replace(/\D/g,'')) || 0
        }
    };

    const response = await fetch("/save", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(structuredData)
    });

    const result = await response.json();

    alert(result.message);
});