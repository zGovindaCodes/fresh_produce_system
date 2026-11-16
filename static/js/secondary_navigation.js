
document.addEventListener("DOMContentLoaded", function () {

    const secondarySidebar =
        document.getElementById("secondarySidebar");

    const secondaryMenuContent =
        document.getElementById("secondaryMenuContent");

    const ajaxContent =
        document.getElementById("ajax-content");

    if (!secondarySidebar || !secondaryMenuContent) {
        console.error("Secondary sidebar elements not found.");
        return;
    }

    // Listen for clicks on main module links
    document.addEventListener("click", async function (event) {

        const moduleLink = event.target.closest(
            "[data-module-menu]"
        );

        if (moduleLink) {
            event.preventDefault();

            console.log("Loading Product Management submenu...");

            try {
                const response = await fetch(moduleLink.href, {
                    method: "GET",
                    headers: {
                        "X-Requested-With": "XMLHttpRequest"
                    },
                    credentials: "same-origin"
                });

                if (!response.ok) {
                    throw new Error(
                        "Failed to load menu: " + response.status
                    );
                }

                if (response.redirected) {
                    window.location.assign(response.url);
                    return;
                }

                const html = await response.text();

                secondaryMenuContent.innerHTML = html;
                secondarySidebar.hidden = false;

            } catch (error) {
                console.error("Submenu error:", error);
            }

            return;
        }

        // Close submenu
        if (event.target.closest("#closeSubmenu")) {
            event.preventDefault();

            secondarySidebar.hidden = true;
            secondaryMenuContent.innerHTML = "";
            return;
        }

        // Load submenu pages using AJAX
        const pageLink = event.target.closest(
            "[data-ajax-page]"
        );

        if (pageLink) {
            event.preventDefault();

            if (!ajaxContent) {
                console.error("AJAX content container not found.");
                return;
            }

            try {
                const response = await fetch(pageLink.href, {
                    method: "GET",
                    headers: {
                        "X-Requested-With": "XMLHttpRequest"
                    },
                    credentials: "same-origin"
                });

                if (!response.ok) {
                    throw new Error(
                        "Failed to load page: " + response.status
                    );
                }

                if (response.redirected) {
                    window.location.assign(response.url);
                    return;
                }

                ajaxContent.innerHTML = await response.text();

                window.history.pushState(
                    {},
                    "",
                    pageLink.href
                );

                document.dispatchEvent(
                    new CustomEvent("ajax:loaded", {
                        detail: { url: pageLink.href }
                    })
                );

            } catch (error) {
                console.error("Page loading error:", error);
            }
        }
    });

});


//hide sub menu when user clicks anywhere outside
document.addEventListener("click", function (event) {
    const submenu = document.querySelector(".secondary-sidebar");

    if (!submenu || submenu.hidden) {
        return;
    }

    const clickedInside = submenu.contains(event.target);

    const clickedNav = event.target.closest(
        ".sidebar .nav-link"
    );

    if (!clickedInside && !clickedNav) {
        submenu.hidden = true;
        submenu.classList.remove("show", "open", "active");
    }
});


