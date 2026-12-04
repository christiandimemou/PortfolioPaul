document.addEventListener("DOMContentLoaded", () => {

    /* =====================================================
       MENU MOBILE
    ===================================================== */

    const menuButton = document.querySelector(".menu-toggle");
    const navigation = document.getElementById("main-navigation");

    function setMenu(open) {
        document.body.classList.toggle("menu-open", open);
        if (!menuButton) return;

        menuButton.setAttribute("aria-expanded", String(open));
        menuButton.setAttribute("aria-label", open ? "Fermer le menu" : "Ouvrir le menu");

        const icon = menuButton.querySelector("i");
        if (icon) icon.className = open ? "fa-solid fa-xmark" : "fa-solid fa-bars";
    }

    if (menuButton) {
        menuButton.addEventListener("click", () => {
            setMenu(!document.body.classList.contains("menu-open"));
        });
    }

    // Fermer le menu après avoir choisi une page
    if (navigation) {
        navigation.addEventListener("click", (event) => {
            if (event.target.closest("a")) setMenu(false);
        });
    }

    // Fermer le menu avec la touche Échap
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && document.body.classList.contains("menu-open")) {
            setMenu(false);
            if (menuButton) menuButton.focus();
        }
    });


    /* =====================================================
       APPARITION DES ÉLÉMENTS AU DÉFILEMENT
    ===================================================== */

    const revealItems = document.querySelectorAll("[data-reveal]");

    if ("IntersectionObserver" in window) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) return;
                entry.target.classList.add("is-visible");
                observer.unobserve(entry.target);
            });
        }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });

        revealItems.forEach((item) => {
            // Léger décalage entre éléments voisins (cartes d'une grille, etc.)
            const siblings = Array.from(item.parentElement.children)
                .filter((el) => el.hasAttribute("data-reveal"));
            const index = siblings.indexOf(item);
            if (index > 0) item.style.transitionDelay = `${Math.min(index, 5) * 80}ms`;

            observer.observe(item);
        });
    } else {
        revealItems.forEach((item) => item.classList.add("is-visible"));
    }


    /* =====================================================
       EN-TÊTE AU DÉFILEMENT ET FLÈCHE HAUT / BAS
    ===================================================== */

    const header = document.getElementById("site-header");
    const arrowButton = document.getElementById("page-navigation-arrow");
    const arrowIcon = arrowButton ? arrowButton.querySelector("i") : null;

    let pointsDown = null;
    let ticking = false;

    const isAtTop = () => window.scrollY <= 80;

    function updateOnScroll() {
        ticking = false;

        if (header) header.classList.toggle("scrolled", window.scrollY > 20);
        if (!arrowButton) return;

        // En haut de page : la flèche descend. Partout ailleurs : elle remonte.
        const down = isAtTop();
        if (down === pointsDown) return;
        pointsDown = down;

        const label = down ? "Aller en bas de la page" : "Remonter en haut de la page";
        arrowIcon.className = down ? "fa-solid fa-arrow-down" : "fa-solid fa-arrow-up";
        arrowButton.setAttribute("aria-label", label);
        arrowButton.title = label;
    }

    if (arrowButton) {
        arrowButton.addEventListener("click", () => {
            window.scrollTo({
                top: isAtTop() ? document.documentElement.scrollHeight : 0,
                behavior: "smooth",
            });
        });
    }

    window.addEventListener("scroll", () => {
        if (!ticking) {
            ticking = true;
            window.requestAnimationFrame(updateOnScroll);
        }
    }, { passive: true });

    updateOnScroll();
});
