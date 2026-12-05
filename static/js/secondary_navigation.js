
document.addEventListener("DOMContentLoaded", function () {

    const secondarySidebar =
        document.getElementById("secondarySidebar");

    const secondaryMenuContent =
        document.getElementById("secondaryMenuContent");

    const ajaxContent =
        document.getElementById("ajax-content");

    const ajaxLoading =
        document.getElementById("ajax-loading");

    if (!secondarySidebar || !secondaryMenuContent || !ajaxContent) {
        console.error("Dashboard navigation elements not found.");
        return;
    }

    let menuController = null;
    let pageController = null;

    // ------------------------------------
    // CLOSE SECONDARY MENU
    // ------------------------------------

    function closeSubmenu() {

        if (menuController) {
            menuController.abort();
            menuController = null;
        }

        secondarySidebar.hidden = true;

        secondarySidebar.classList.remove(
            "show",
            "open",
            "active"
        );

        secondaryMenuContent.innerHTML = "";
    }

    // ------------------------------------
    // OPEN MODULE SUBMENU
    // ------------------------------------

    async function openSubmenu(url) {

        if (menuController) {
            menuController.abort();
        }

        const controller = new AbortController();
        menuController = controller;

        closeSubmenuWithoutAborting();

        try {

            const response = await fetch(url, {
                method: "GET",
                headers: {
                    "X-Requested-With": "XMLHttpRequest"
                },
                credentials: "same-origin",
                signal: controller.signal
            });

            if (response.redirected) {
                window.location.assign(response.url);
                return;
            }

            if (!response.ok) {
                throw new Error(
                    "Failed to load submenu: " + response.status
                );
            }

            const html = await response.text();

            if (menuController !== controller) return;

            secondaryMenuContent.innerHTML = html;
            secondarySidebar.hidden = false;

        } catch (error) {

            if (error.name !== "AbortError") {
                console.error("Submenu error:", error);
            }

        } finally {

            if (menuController === controller) {
                menuController = null;
            }
        }
    }

    function closeSubmenuWithoutAborting() {
        secondarySidebar.hidden = true;
        secondarySidebar.classList.remove(
            "show",
            "open",
            "active"
        );
        secondaryMenuContent.innerHTML = "";
    }

    // ------------------------------------
    // LOAD DASHBOARD CONTENT
    // ------------------------------------

    function activateInsertedScripts(container) {
        container.querySelectorAll("script").forEach((original) => {
            const script = document.createElement("script");

            for (const attribute of original.attributes) {
                script.setAttribute(attribute.name, attribute.value);
            }

            script.async = false;
            script.textContent = original.textContent;
            original.replaceWith(script);
        });
    }

    async function loadPage(url, updateHistory = true) {

        if (pageController) {
            pageController.abort();
        }

        const controller = new AbortController();
        pageController = controller;

        closeSubmenu();

        ajaxLoading?.classList.remove("d-none");
        ajaxContent.setAttribute("aria-busy", "true");

        try {

            const response = await fetch(url, {
                method: "GET",
                headers: {
                    "X-Requested-With": "XMLHttpRequest"
                },
                credentials: "same-origin",
                signal: controller.signal
            });

            if (response.redirected) {
                window.location.assign(response.url);
                return;
            }

            if (!response.ok) {
                throw new Error(
                    "Failed to load page: " + response.status
                );
            }

            const html = await response.text();

            if (pageController !== controller) return;

            ajaxContent.innerHTML = html;
            activateInsertedScripts(ajaxContent);

            if (updateHistory) {
                window.history.pushState(
                    { ajaxPage: true },
                    "",
                    url
                );
            }

            window.scrollTo({
                top: 0,
                behavior: "instant"
            });

            document.dispatchEvent(
                new CustomEvent("ajax:loaded", {
                    detail: { url: url }
                })
            );

        } catch (error) {

            if (error.name === "AbortError") return;

            console.error("Page loading error:", error);

            ajaxContent.innerHTML = `
                <div class="alert alert-danger">
                    Unable to load the requested page.
                    Please try again.
                </div>
            `;

        } finally {

            if (pageController === controller) {
                pageController = null;
                ajaxLoading?.classList.add("d-none");
                ajaxContent.removeAttribute("aria-busy");
            }
        }
    }

    // ------------------------------------
    // CLICK HANDLER
    // ------------------------------------

    document.addEventListener("click", function (event) {

        // Close button
        if (event.target.closest("#closeSubmenu")) {
            event.preventDefault();
            closeSubmenu();
            return;
        }

        // Main module navigation
        const moduleLink = event.target.closest(
            "a[data-module-menu]"
        );

        if (moduleLink) {

            event.preventDefault();

            openSubmenu(moduleLink.href);
            return;
        }

        // Submenu pages and Dashboard link
        const pageLink = event.target.closest(
            "a[data-ajax-page]"
        );

        if (pageLink) {

            if (
                event.button !== 0 ||
                event.ctrlKey ||
                event.metaKey ||
                event.shiftKey ||
                event.altKey ||
                pageLink.target === "_blank"
            ) return;

            event.preventDefault();

            loadPage(pageLink.href);
            return;
        }

        // Click outside submenu
        if (
            !secondarySidebar.hidden &&
            !secondarySidebar.contains(event.target) &&
            !event.target.closest("a[data-module-menu]")
        ) {
            closeSubmenu();
        }
    });

    // ------------------------------------
    // BROWSER BACK / FORWARD
    // ------------------------------------

    window.addEventListener("popstate", function () {
        loadPage(window.location.href, false);
    });

});

const purchaseForm = document.getElementById(
    "purchaseOrderForm"
);

if (purchaseForm) {

    calculatePurchaseTotal(purchaseForm);

}