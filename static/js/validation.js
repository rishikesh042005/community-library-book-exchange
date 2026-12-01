/* Client-side validation (server-side validation still enforces every rule). */
(function () {
  var MAX_AVATAR = 2 * 1024 * 1024;
  var AVATAR_EXT = ["jpg", "jpeg", "png", "gif", "webp"];

  function setError(input, msg) {
    var field = input.closest(".field");
    if (!field) return;
    var el = field.querySelector(".js-error");
    if (!msg) {
      if (el) el.remove();
      field.classList.remove("has-error");
      return;
    }
    if (!el) {
      el = document.createElement("small");
      el.className = "error-text js-error";
      field.appendChild(el);
    }
    el.textContent = msg;
    field.classList.add("has-error");
  }

  function isbnValid(raw) {
    var s = raw.replace(/[\s-]/g, "").toUpperCase(), i, t = 0;
    if (/^\d{13}$/.test(s)) {
      for (i = 0; i < 12; i++) t += parseInt(s[i], 10) * (i % 2 ? 3 : 1);
      return String((10 - (t % 10)) % 10) === s[12];
    }
    if (/^\d{9}[\dX]$/.test(s)) {
      for (i = 0; i < 10; i++) t += (10 - i) * (s[i] === "X" ? 10 : parseInt(s[i], 10));
      return t % 11 === 0;
    }
    return false;
  }

  function checkInput(input) {
    var v = input.value, msg = "";
    if (input.dataset.isbn !== undefined && input.dataset.isbn) {
      if (!v.trim()) msg = "ISBN is required.";
      else if (!isbnValid(v)) msg = "Enter a valid ISBN-10 or ISBN-13 (check digit must match).";
    } else if (input.type === "file" && input.files && input.files.length) {
      var f = input.files[0], ext = f.name.split(".").pop().toLowerCase();
      if (AVATAR_EXT.indexOf(ext) === -1) msg = "Allowed types: " + AVATAR_EXT.join(", ") + ".";
      else if (f.size > MAX_AVATAR) msg = "Image must be 2 MB or smaller.";
    } else if (input.hasAttribute("required") && !v.trim()) {
      msg = "This field is required.";
    } else if (input.type === "number" && v !== "") {
      var n = Number(v);
      if (input.min !== "" && n < Number(input.min)) msg = "Minimum value is " + input.min + ".";
      else if (input.max !== "" && n > Number(input.max)) msg = "Maximum value is " + input.max + ".";
    } else if (input.minLength > 0 && v.trim().length > 0 && v.trim().length < input.minLength) {
      msg = "Please enter at least " + input.minLength + " characters.";
    }
    setError(input, msg);
    return !msg;
  }

  document.querySelectorAll("form[data-validate]").forEach(function (form) {
    var inputs = form.querySelectorAll("input, textarea, select");
    inputs.forEach(function (input) {
      if (input.type === "hidden" || input.type === "checkbox") return;
      input.addEventListener("blur", function () { checkInput(input); });
      if (input.type === "file") input.addEventListener("change", function () { checkInput(input); });
    });
    form.addEventListener("submit", function (e) {
      var ok = true;
      inputs.forEach(function (input) {
        if (input.type === "hidden" || input.type === "checkbox") return;
        if (!checkInput(input)) ok = false;
      });
      if (!ok) {
        e.preventDefault();
        var first = form.querySelector(".has-error input, .has-error textarea, .has-error select");
        if (first) first.focus();
      }
    });
  });
})();
