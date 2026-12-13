"use strict";

document.addEventListener("DOMContentLoaded", () => {
  const navLinks = document.querySelectorAll("#main-navbar .nav-link");
  const sections = ["beranda", "tentang", "privasi"]
    .map((id) => document.getElementById(id))
    .filter(Boolean);

  let isManualClick = false;
  let clickTimer = null;

  function setActiveNav(targetId) {
    navLinks.forEach((link) => {
      link.classList.toggle("is-active", link.dataset.navTarget === targetId);
    });
  }

  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener("click", () => {
      const id = anchor.getAttribute("href").replace("#", "");
      if (!["beranda", "tentang", "privasi"].includes(id)) return;

      isManualClick = true;
      setActiveNav(id);
      clearTimeout(clickTimer);
      clickTimer = setTimeout(() => {
        isManualClick = false;
      }, 1000);
    });
  });

  function updateOnScroll() {
    if (isManualClick) return;

    const scrollPos = window.scrollY + 180;
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 40) {
      setActiveNav("privasi");
      return;
    }

    let currentId = "beranda";
    for (const section of sections) {
      if (scrollPos >= section.offsetTop) currentId = section.id;
    }
    setActiveNav(currentId);
  }

  window.addEventListener("scroll", updateOnScroll, { passive: true });
  updateOnScroll();
});
