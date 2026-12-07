// Small progressive enhancement: dismiss flash messages after a few seconds.
document.querySelectorAll(".flash").forEach((item) => {
  window.setTimeout(() => {
    item.style.transition = "opacity .3s ease";
    item.style.opacity = "0";
    window.setTimeout(() => item.remove(), 350);
  }, 5500);
});
