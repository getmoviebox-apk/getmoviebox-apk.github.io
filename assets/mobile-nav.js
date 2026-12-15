(function () {
  "use strict";

  function initMobileNav() {
    var toggleBtn = document.getElementById("mbapk-mobile-toggle");
    var mobileNav = document.getElementById("mbapk-mobile-nav");
    if (!toggleBtn || !mobileNav) return;

    function setOpen(open) {
      mobileNav.classList.toggle("is-open", open);
      toggleBtn.classList.toggle("is-active", open);
      toggleBtn.setAttribute("aria-expanded", open ? "true" : "false");
      toggleBtn.setAttribute("aria-label", open ? "Close navigation menu" : "Open navigation menu");
      mobileNav.setAttribute("aria-hidden", open ? "false" : "true");
    }

    toggleBtn.addEventListener("click", function (e) {
      e.preventDefault();
      e.stopPropagation();
      setOpen(!mobileNav.classList.contains("is-open"));
    });

    mobileNav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        setOpen(false);
      });
    });

    document.addEventListener("click", function (e) {
      if (mobileNav.classList.contains("is-open") && !mobileNav.contains(e.target) && !toggleBtn.contains(e.target)) {
        setOpen(false);
      }
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && mobileNav.classList.contains("is-open")) {
        setOpen(false);
        toggleBtn.focus();
      }
    });

    window.addEventListener("resize", function () {
      if (window.innerWidth > 1024 && mobileNav.classList.contains("is-open")) {
        setOpen(false);
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initMobileNav);
  } else {
    initMobileNav();
  }
})();
