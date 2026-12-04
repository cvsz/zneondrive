const $ = (selector) => document.querySelector(selector);

const dot = $("#status-dot");
const label = $("#status-label");
const detail = $("#status-detail");

async function checkStatus() {
  dot.className = "status-dot";
  label.textContent = "Checking service…";
  detail.textContent = "Checking the Go API health endpoint.";

  try {
    const response = await fetch("/api/healthz", {
      cache: "no-store",
      headers: { accept: "text/plain,application/json" },
    });
    if (!response.ok) throw new Error(\`HTTP \${response.status}\`);
    dot.classList.add("ok");
    label.textContent = "Service plane online";
    detail.textContent = "Public website reached the zNeonDrive Go API health endpoint.";
  } catch {
    dot.classList.add("bad");
    label.textContent = "Service plane unavailable";
    detail.textContent = "Website is online, but the Go API health check is not currently reachable.";
  }
}

$("#status-refresh").addEventListener("click", checkStatus);
$("#year").textContent = String(new Date().getFullYear());
checkStatus();

function safePortraitPath(value) {
  if (
    typeof value !== "string" ||
    value.length === 0 ||
    value.length > 512 ||
    !value.startsWith("/assets/characters/") ||
    /[\\\\?#\\u0000-\\u001f\\u007f]/.test(value) ||
    /%(?:2f|5c|2e)/i.test(value)
  ) {
    return null;
  }

  try {
    const url = new URL(value, window.location.origin);
    if (url.origin !== window.location.origin) return null;
    if (url.search || url.hash) return null;
    if (url.pathname !== value) return null;

    const decodedPath = decodeURIComponent(url.pathname);
    if (
      decodedPath.includes("\\\\") ||
      decodedPath.split("/").some((segment) => segment === "." || segment === "..")
    ) {
      return null;
    }
    if (!/^\\/assets\\/characters\\/[a-z0-9_-]+\\.(png|jpe?g|webp|avif)$/i.test(decodedPath)) {
      return null;
    }
    return url.pathname;
  } catch {
    return null;
  }
}

function appendTextElement(parent, tagName, className, value) {
  const element = document.createElement(tagName);
  if (className) element.className = className;
  element.textContent = String(value ?? "");
  parent.appendChild(element);
  return element;
}

async function loadCrew() {
  const grid = $("#crew-grid");
  if (!grid) return;

  try {
    const response = await fetch("/characters.json", { cache: "no-store" });
    if (!response.ok) throw new Error(\`HTTP \${response.status}\`);

    const data = await response.json();
    if (!data || !Array.isArray(data.characters)) {
      throw new Error("Invalid character catalog");
    }

    const fragment = document.createDocumentFragment();
    for (const character of data.characters) {
      if (!character || typeof character !== "object") continue;

      const card = document.createElement("article");
      card.className = "card crew-card";
      const accent = typeof character.accent === "string" && /^#[0-9a-f]{6}$/i.test(character.accent)
        ? character.accent
        : "#22d3ee";
      card.style.setProperty("--accent", accent);

      const image = document.createElement("img");
      image.loading = "lazy";
      image.alt = \`\${String(character.name_en ?? "Crew member")} portrait\`;
      const portraitPath = safePortraitPath(character.portrait);
      if (portraitPath) image.src = portraitPath;
      card.appendChild(image);

      const content = document.createElement("div");
      const heading = document.createElement("h3");
      heading.appendChild(document.createTextNode(String(character.name_en ?? "")));
      const thaiName = document.createElement("small");
      thaiName.textContent = String(character.name_th ?? "");
      heading.appendChild(document.createTextNode(" "));
      heading.appendChild(thaiName);
      content.appendChild(heading);

      appendTextElement(content, "p", "crew-kind", \`\${String(character.kind_th ?? "")} · \${String(character.faction ?? "")}\`);
      appendTextElement(content, "p", "", character.bio_en ?? "");

      const stats = document.createElement("div");
      stats.className = "stat-row";
      for (const key of ["spd", "hdl", "arm", "tec", "chr"]) {
        appendTextElement(stats, "span", "", \`\${key.toUpperCase()} \${String(character.stats?.[key] ?? "—")}\`);
      }
      content.appendChild(stats);
      card.appendChild(content);
      fragment.appendChild(card);
    }

    grid.replaceChildren(fragment);
  } catch {
    const fallback = $("#crew-fallback");
    if (fallback) fallback.textContent = "Crew gallery unavailable right now.";
  }
}

loadCrew();
