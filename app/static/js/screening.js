"use strict";

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("screening-form");
  if (!form) return;

  const steps = document.querySelectorAll(".form-step");
  const indicators = document.querySelectorAll(".step-indicator");
  const btnHome = document.getElementById("btn-home");
  const btnPrev = document.getElementById("btn-prev");
  const btnNext = document.getElementById("btn-next");
  const btnSubmit = document.getElementById("btn-submit");
  const errorBox = document.getElementById("form-error");
  const consentCheck = document.getElementById("consent_contact");
  const contactField = document.getElementById("contact_field");
  let currentStep = 1;

  if (consentCheck && contactField) {
    consentCheck.addEventListener("change", () => {
      contactField.classList.toggle("hidden", !consentCheck.checked);
    });
  }

  function validateStep(stepNum) {
    errorBox.classList.add("hidden");
    const activeSection = document.querySelector(
      `.form-step[data-step="${stepNum}"]`,
    );
    const requiredInputs = activeSection.querySelectorAll("input[required]");

    for (const input of requiredInputs) {
      if (input.type === "radio") {
        const groupChecked = activeSection.querySelector(
          `input[name="${input.name}"]:checked`,
        );
        if (!groupChecked) {
          errorBox.textContent =
            "Silakan pilih salah satu opsi terlebih dahulu sebelum melanjutkan.";
          errorBox.classList.remove("hidden");
          return false;
        }
      } else if (input.type === "checkbox") {
        if (!input.checked) {
          errorBox.textContent =
            "Silakan centang persetujuan sukarela terlebih dahulu sebelum mengirim.";
          errorBox.classList.remove("hidden");
          input.focus();
          return false;
        }
      } else if (!input.value.trim() || !input.checkValidity()) {
        errorBox.textContent =
          "Pastikan semua kolom pada langkah ini sudah diisi dengan benar.";
        errorBox.classList.remove("hidden");
        input.focus();
        return false;
      }
    }
    return true;
  }

  function updateUI() {
    steps.forEach((s) =>
      s.classList.toggle("hidden", Number(s.dataset.step) !== currentStep),
    );
    indicators.forEach((ind) => {
      const s = Number(ind.dataset.step);
      const dot = ind.querySelector(".step-dot");
      ind.classList.toggle("opacity-50", s > currentStep);
      dot.className =
        s <= currentStep
          ? "step-dot w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold bg-terra-400 text-white shrink-0"
          : "step-dot w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold bg-cream-200 text-ink-800 shrink-0";
    });

    if (btnHome) btnHome.classList.toggle("hidden", currentStep !== 1);
    if (btnPrev) btnPrev.classList.toggle("hidden", currentStep === 1);
    btnNext.classList.toggle("hidden", currentStep === steps.length);
    btnSubmit.classList.toggle("hidden", currentStep !== steps.length);
  }

  btnNext.addEventListener("click", () => {
    if (validateStep(currentStep)) {
      currentStep++;
      updateUI();
    }
  });

  btnPrev.addEventListener("click", () => {
    errorBox.classList.add("hidden");
    if (currentStep > 1) {
      currentStep--;
      updateUI();
    }
  });

  // Cegah tombol Enter me-reload halaman / balik ke tahap 1
  form.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && e.target.tagName !== "TEXTAREA") {
      e.preventDefault();
      if (currentStep < steps.length) {
        btnNext.click();
      } else {
        btnSubmit.click();
      }
    }
  });

  form.addEventListener("submit", (e) => {
    if (currentStep < steps.length) {
      e.preventDefault();
      if (validateStep(currentStep)) {
        currentStep++;
        updateUI();
      }
      return;
    }

    if (!validateStep(currentStep)) {
      e.preventDefault();
    }
  });
});