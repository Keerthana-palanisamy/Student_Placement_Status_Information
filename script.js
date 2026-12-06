document.addEventListener("DOMContentLoaded", function () {

    // Automatically hide alert messages
    setTimeout(function () {

        const alerts = document.querySelectorAll(".alert");

        alerts.forEach(function (alert) {

            const closeButton =
                alert.querySelector(".btn-close");

            if (closeButton) {
                closeButton.click();
            }

        });

    }, 4000);

});


function confirmDelete() {

    return confirm(
        "Are you sure you want to delete this student record?"
    );

}