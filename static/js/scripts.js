document.addEventListener("DOMContentLoaded", () => {
  const stamp = document.querySelector(".stamp");
  if (stamp) {
    // small delay so the thunk feels intentional rather than instant
    setTimeout(() => stamp.classList.add("stamp-visible"), 150);
  }
});
document.addEventListener("DOMContentLoaded", function () {

    const form = document.querySelector("form");
    const input = document.querySelector(".url-input");
    const error = document.getElementById("error-message");

    form.addEventListener("submit", function (e) {

        if (input.value.trim() === "") {
            e.preventDefault();
            error.textContent = "⚠ Please enter a URL.";
            error.style.display = "block";
        } else {
            error.style.display = "none";
        }

    });

});