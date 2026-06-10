const fileInput = document.querySelector('input[type="file"]');
const message = document.querySelector('.message');

if (fileInput && message) {
    fileInput.addEventListener('change', function () {
        if (fileInput.files.length > 0) {
            message.textContent = "Bestand gekozen: " + fileInput.files[0].name;
        }
    });
}

function toggleMenu() {
    const menu = document.getElementById("sideMenu");
    const overlay = document.getElementById("overlay");

    menu.classList.toggle("active");
    overlay.classList.toggle("active");
}
const preview = document.getElementById("preview");

if (fileInput && preview) {
    fileInput.addEventListener("change", function () {

        if (this.files && this.files[0]) {

            const reader = new FileReader();

            reader.onload = function (e) {
                preview.src = e.target.result;
                preview.style.display = "block";
            };

            reader.readAsDataURL(this.files[0]);
        }
    });
}