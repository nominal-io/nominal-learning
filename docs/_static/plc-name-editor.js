export function editName(button, name, save) {
  const input = document.createElement("input");
  input.className = "plc-rename";
  input.type = "text";
  input.value = name;
  input.setAttribute("aria-label", `Rename ${name}`);
  input.spellcheck = false;
  input.autocomplete = "off";
  button.replaceWith(input);

  let done = false;
  function finish(focus) {
    if (done) return;
    done = true;
    input.replaceWith(button);
    if (focus) button.focus();
  }

  input.addEventListener("input", () => {
    input.setCustomValidity("");
    input.removeAttribute("aria-invalid");
  });
  input.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      event.preventDefault();
      event.stopPropagation();
      finish(true);
    } else if (event.key === "Enter" && !event.isComposing) {
      event.preventDefault();
      const proposed = input.value.trim();
      if (proposed !== name && !/^[A-Za-z_][A-Za-z0-9_]{0,23}$/.test(proposed)) {
        input.setCustomValidity("Use up to 24 letters, digits, or underscores. Start with a letter or underscore.");
        input.setAttribute("aria-invalid", "true");
        input.reportValidity();
        return;
      }
      finish(true);
      if (proposed !== name) save(proposed);
    }
  });
  input.addEventListener("blur", () => finish(false));
  input.focus();
  input.select();
}
