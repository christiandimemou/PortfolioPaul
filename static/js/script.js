document.addEventListener("DOMContentLoaded", () => {

    const themeToggle =
        document.querySelector(".theme-toggle");

    const mobileButton =
        document.querySelector(".mobile-menu-button");


    /*
    =====================================================
    THEME BUTTON
    =====================================================
    */

    if (themeToggle) {

        themeToggle.addEventListener("click", () => {

            document.body.classList.toggle("light-mode");

        });

    }


    /*
    =====================================================
    MOBILE MENU
    =====================================================
    */

    if (mobileButton) {

        mobileButton.addEventListener("click", () => {

            document.body.classList.toggle("menu-open");

        });

    }


    /*
    =====================================================
    BUTTON MICRO-INTERACTION
    =====================================================
    */

    document.querySelectorAll(".btn").forEach((button) => {

        button.addEventListener("mousemove", (event) => {

            const rect =
                button.getBoundingClientRect();

            const x =
                event.clientX - rect.left;

            const y =
                event.clientY - rect.top;

            button.style.setProperty(
                "--mouse-x",
                `${x}px`
            );

            button.style.setProperty(
                "--mouse-y",
                `${y}px`
            );

        });

    });

});



/* =====================================================
   HEADER FIXE ET FLÈCHE DE NAVIGATION
===================================================== */

document.addEventListener("DOMContentLoaded", function () {
    const header = document.querySelector(".site-header");
    const arrowButton = document.getElementById("page-navigation-arrow");

    if (!header || !arrowButton) {
        return;
    }

    const arrowIcon = arrowButton.querySelector("i");

    function updateNavigation() {
        const scrollTop = window.scrollY;
        const maxScroll = Math.max(
            0,
            document.documentElement.scrollHeight - window.innerHeight
        );

        // Modifier l'apparence du header au défilement
        header.classList.toggle("scrolled", scrollTop > 20);

        // Choisir la direction de la flèche
        const atBottom = scrollTop >= maxScroll - 80;
        const atTop = scrollTop <= 80;

        if (atBottom && !atTop) {
            arrowIcon.className = "fa-solid fa-arrow-up";
            arrowButton.setAttribute(
                "aria-label",
                "Remonter en haut de la page"
            );
            arrowButton.title = "Remonter en haut de la page";
        } else if (atTop) {
            arrowIcon.className = "fa-solid fa-arrow-down";
            arrowButton.setAttribute(
                "aria-label",
                "Aller en bas de la page"
            );
            arrowButton.title = "Aller en bas de la page";
        } else {
            arrowIcon.className = "fa-solid fa-arrow-up";
            arrowButton.setAttribute(
                "aria-label",
                "Remonter en haut de la page"
            );
            arrowButton.title = "Remonter en haut de la page";
        }
    }

    arrowButton.addEventListener("click", function () {
        const maxScroll = Math.max(
            0,
            document.documentElement.scrollHeight - window.innerHeight
        );

        const scrollTop = window.scrollY;
        const atBottom = scrollTop >= maxScroll - 80;
        const atTop = scrollTop <= 80;

        // En haut : aller en bas.
        // Ailleurs : remonter en haut.
        window.scrollTo({
            top: atTop && !atBottom
                ? document.documentElement.scrollHeight
                : 0,
            behavior: "smooth"
        });
    });

    window.addEventListener("scroll", updateNavigation, {
        passive: true
    });

    window.addEventListener("resize", updateNavigation);

    updateNavigation();
});