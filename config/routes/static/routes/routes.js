document.getElementById("routeForm").addEventListener("submit", function (e) {
    e.preventDefault();

    const data = {
        parent: document.getElementById("parent").value,
        child: document.getElementById("child").value,
        position: document.getElementById("position").value,
        duration: document.getElementById("duration").value
    };

    fetch("/add-route/", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCSRFToken()
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(result => {
        if (result.success) {
            addRowToTable(result.route);
            document.getElementById("routeForm").reset();
        } else {
            alert(result.error);
        }
    });
});

function addRowToTable(route) {
    const table = document.querySelector("#routesTable tbody");
    const row = table.insertRow();

    row.innerHTML = `
        <td>${route.parent}</td>
        <td>${route.child}</td>
        <td>${route.position}</td>
        <td>${route.duration}</td>
    `;
}

function updateRoute(id) {
    const duration = document.getElementById(`dur${id}`).value;
    const position = document.getElementById(`pos${id}`).value;

    fetch(`/update-route/${id}/`, {
        method: "POST",
        headers: {
            "X-CSRFToken": getCSRFToken(),
            "Content-Type": "application/x-www-form-urlencoded"
        },
        body: `duration=${duration}&position=${position}`
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            alert("Updated successfully");
            location.reload();
        } else {
            alert(data.error);
        }
    });
}


function deleteRoute(id) {
    if (!confirm("Are you sure you want to delete this route?")) return;

    fetch(`/delete-route/${id}/`, {
        method: "POST",
        headers: {
            "X-CSRFToken": getCSRFToken()
        }
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            location.reload();
        } else {
            alert(data.error);
        }
    });
}



function getCSRFToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]').value;
}
