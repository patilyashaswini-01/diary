document.addEventListener("DOMContentLoaded", function () {
  var root = document.documentElement;
  var savedTheme = window.localStorage.getItem("little-moments-theme");

  function setTheme(theme) {
    var dark = theme === "dark";
    root.setAttribute("data-theme", dark ? "dark" : "light");
    window.localStorage.setItem("little-moments-theme", dark ? "dark" : "light");
    document.querySelectorAll("[data-theme-toggle]").forEach(function (button) {
      var icon = button.querySelector("i");
      button.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");
      if (icon) {
        icon.classList.toggle("fa-sun", dark);
        icon.classList.toggle("fa-moon", !dark);
        icon.classList.toggle("fa-regular", !dark);
        icon.classList.toggle("fa-solid", dark);
      }
    });
  }

  setTheme(savedTheme === "dark" ? "dark" : "light");
  document.querySelectorAll("[data-theme-toggle]").forEach(function (button) {
    button.addEventListener("click", function () {
      setTheme(root.getAttribute("data-theme") === "dark" ? "light" : "dark");
    });
  });

  var sidebar = document.getElementById("sidebar");
  var menuToggle = document.getElementById("menuToggle");
  var scrim = document.getElementById("sidebarScrim");

  function closeSidebar() {
    if (!sidebar || !menuToggle) return;
    sidebar.classList.remove("open");
    menuToggle.setAttribute("aria-expanded", "false");
    if (scrim) scrim.classList.remove("is-visible");
  }

  if (sidebar && menuToggle) {
    menuToggle.addEventListener("click", function () {
      var isOpen = sidebar.classList.toggle("open");
      menuToggle.setAttribute("aria-expanded", String(isOpen));
      if (scrim) scrim.classList.toggle("is-visible", isOpen);
    });
    if (scrim) scrim.addEventListener("click", closeSidebar);
    sidebar.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", closeSidebar);
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeSidebar();
    });
  }

  var revealItems = document.querySelectorAll("[data-reveal]");
  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var revealObserver = new IntersectionObserver(function (items, observer) {
      items.forEach(function (item) {
        if (item.isIntersecting) {
          item.target.classList.add("is-visible");
          observer.unobserve(item.target);
        }
      });
    }, { threshold: 0.12 });
    revealItems.forEach(function (item) { revealObserver.observe(item); });
  } else {
    revealItems.forEach(function (item) { item.classList.add("is-visible"); });
  }

  var calendar = document.getElementById("miniCalendar");
  var calendarTitle = document.getElementById("miniCalendarTitle");
  if (calendar) {
    var now = new Date();
    var year = now.getFullYear();
    var month = now.getMonth();
    var weekdayLabels = ["M", "T", "W", "T", "F", "S", "S"];
    var firstWeekday = (new Date(year, month, 1).getDay() + 6) % 7;
    var monthLength = new Date(year, month + 1, 0).getDate();

    if (calendarTitle) {
      calendarTitle.textContent = new Intl.DateTimeFormat(undefined, { month: "long", year: "numeric" }).format(now);
    }
    weekdayLabels.forEach(function (label) {
      var dayName = document.createElement("span");
      dayName.className = "calendar-day-name";
      dayName.textContent = label;
      calendar.appendChild(dayName);
    });
    for (var blank = 0; blank < firstWeekday; blank += 1) {
      var emptyCell = document.createElement("span");
      emptyCell.className = "calendar-blank";
      emptyCell.setAttribute("aria-hidden", "true");
      calendar.appendChild(emptyCell);
    }
    for (var day = 1; day <= monthLength; day += 1) {
      var dayCell = document.createElement("span");
      dayCell.className = day === now.getDate() ? "calendar-day calendar-today" : "calendar-day";
      dayCell.textContent = String(day);
      if (day === now.getDate()) dayCell.setAttribute("aria-current", "date");
      calendar.appendChild(dayCell);
    }
  }

  document.querySelectorAll("[data-toast-close]").forEach(function (button) {
    button.addEventListener("click", function () {
      var toast = button.closest(".toast-message");
      if (toast) {
        toast.classList.add("toast-leaving");
        window.setTimeout(function () { toast.remove(); }, 260);
      }
    });
  });
  document.querySelectorAll(".toast-message").forEach(function (toast) {
    window.setTimeout(function () {
      if (toast.isConnected) {
        toast.classList.add("toast-leaving");
        window.setTimeout(function () { toast.remove(); }, 260);
      }
    }, 6000);
  });

  document.querySelectorAll('input[type="file"]').forEach(function (input) {
    input.addEventListener("change", function () {
      var preview = input.parentElement.querySelector("[data-upload-preview]");
      var file = input.files && input.files[0];
      if (!preview || !file || !file.type.startsWith("image/")) return;
      var image = preview.querySelector("img");
      if (!image) {
        preview.replaceChildren();
        image = document.createElement("img");
        image.alt = "Selected diary photo preview";
        preview.appendChild(image);
        var caption = document.createElement("span");
        caption.textContent = "Photo preview";
        preview.appendChild(caption);
      }
      if (image.dataset.previewUrl) URL.revokeObjectURL(image.dataset.previewUrl);
      image.dataset.previewUrl = URL.createObjectURL(file);
      image.src = image.dataset.previewUrl;
    });
  });
});
