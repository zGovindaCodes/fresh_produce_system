var userMgmtBound = false;

document.addEventListener("ajax:loaded", function () {
    userMgmtBound = false;
    bindUserManagementActions();
});

document.addEventListener("DOMContentLoaded", function () {
    bindUserManagementActions();
});

function bindUserManagementActions() {
    if (userMgmtBound) return;

    const ajaxContent = document.getElementById("ajax-content");
    if (!ajaxContent) return;

    ajaxContent.addEventListener("click", handleUserAction);
    userMgmtBound = true;
}

function handleUserAction(event) {
    const btn = event.target.closest("[data-action]");
    if (!btn) return;

    const action = btn.dataset.action;
    const memberId = btn.dataset.memberId;

    if (action === "add-user") {
        event.preventDefault();
        loadAjaxPage("/accounts/users/add/");
        return;
    }

    if (action === "modify-user" && memberId) {
        event.preventDefault();
        loadAjaxPage("/accounts/users/" + memberId + "/edit/");
        return;
    }

    if (action === "deactivate-user" && memberId) {
        event.preventDefault();
        if (!confirm("Deactivate this user?")) return;
        submitPost("/accounts/users/" + memberId + "/deactivate/");
        return;
    }

    if (action === "delete-user" && memberId) {
        event.preventDefault();
        loadAjaxPage("/accounts/users/" + memberId + "/delete/");
        return;
    }
}

function loadAjaxPage(url) {
    const ajaxContent = document.getElementById("ajax-content");
    const ajaxLoading = document.getElementById("ajax-loading");

    ajaxLoading?.classList.remove("d-none");

    fetch(url, {
        method: "GET",
        headers: { "X-Requested-With": "XMLHttpRequest" },
        credentials: "same-origin"
    })
    .then(function (response) {
        if (response.redirected) {
            window.location.assign(response.url);
            return null;
        }
        if (!response.ok) throw new Error("HTTP " + response.status);
        return response.text();
    })
    .then(function (html) {
        if (!html) return;
        ajaxContent.innerHTML = html;
        window.history.pushState({ ajaxPage: true }, "", url);
        window.scrollTo({ top: 0, behavior: "instant" });
        userMgmtBound = false;
        document.dispatchEvent(new CustomEvent("ajax:loaded", { detail: { url: url } }));
    })
    .catch(function (err) {
        console.error("Failed to load page:", err);
        ajaxContent.innerHTML = '<div class="alert alert-danger m-3">Unable to load the requested page. Please try again.</div>';
    })
    .finally(function () {
        ajaxLoading?.classList.add("d-none");
    });
}

function submitPost(url) {
    const csrfToken = document.cookie
        .split("; ")
        .find(row => row.startsWith("csrftoken="))
        ?.split("=")[1];

    fetch(url, {
        method: "POST",
        headers: {
            "X-Requested-With": "XMLHttpRequest",
            "X-CSRFToken": csrfToken || ""
        },
        credentials: "same-origin"
    })
    .then(function () {
        window.location.href = "/accounts/users/";
    })
    .catch(function () {
        window.location.href = "/accounts/users/";
    });
}
