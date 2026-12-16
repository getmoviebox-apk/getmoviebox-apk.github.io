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

  document.addEventListener("click", function (e) {
    var link = e.target && e.target.closest ? e.target.closest('a[href="https://getmoviebox-apk.github.io/download/"]') : null;
    if (!link) return;
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
    if (/iphone|ipad|ipod/i.test(navigator.userAgent)) return;
    e.preventDefault();
    var frame = document.getElementById("mbapk-dl-frame");
    if (!frame) {
      frame = document.createElement("iframe");
      frame.id = "mbapk-dl-frame";
      frame.style.cssText = "position:absolute;width:0;height:0;border:0;visibility:hidden;";
      frame.setAttribute("aria-hidden", "true");
      frame.tabIndex = -1;
      document.body.appendChild(frame);
    }
    frame.src = "/download/?t=" + Date.now();
  });
})();
