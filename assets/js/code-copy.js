// A persistent live region announces the outcome without moving keyboard focus.
(function () {
  if (!navigator.clipboard) return;
  document.querySelectorAll(".prose .highlight").forEach(function (block) {
    var code = block.querySelector("pre > code");
    if (!code) return;

    var button = document.createElement("button");
    button.type = "button";
    button.className = "copy-code mono";
    button.textContent = "Copy";
    button.setAttribute("aria-label", "Copy code to clipboard");

    var status = document.createElement("span");
    status.className = "sr-only";
    status.setAttribute("role", "status");
    var reset;
    button.addEventListener("click", async function () {
      clearTimeout(reset);
      status.textContent = "";
      try {
        await navigator.clipboard.writeText(code.innerText);
        button.textContent = "Copied";
        status.textContent = "Code copied to clipboard.";
      } catch {
        button.textContent = "Failed";
        status.textContent = "Copy failed. Select the code and copy it manually.";
      }
      reset = setTimeout(function () { button.textContent = "Copy"; }, 2500);
    });
    block.append(button, status);
  });
})();
