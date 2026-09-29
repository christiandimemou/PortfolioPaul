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