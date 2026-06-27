const chatLog = document.querySelector("#chatLog");
const chatForm = document.querySelector("#chatForm");
const messageInput = document.querySelector("#messageInput");
const assistantTemplate = document.querySelector("#assistantTemplate");
const traceBox = document.querySelector("#traceBox");
const sourcesBox = document.querySelector("#sourcesBox");
const moduleRail = document.querySelector("#moduleRail");
const modelStatus = document.querySelector("#modelStatus");

const sessionKey = "bankA.crmCopilot.sessionId";
let sessionId = localStorage.getItem(sessionKey) || crypto.randomUUID();
localStorage.setItem(sessionKey, sessionId);

document.querySelectorAll("[data-prompt]").forEach((button) => {
  button.addEventListener("click", () => {
    messageInput.value = button.dataset.prompt;
    chatForm.requestSubmit();
  });
});

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = messageInput.value.trim();
  if (!message) return;

  appendUserMessage(message);
  messageInput.value = "";
  setBusy(true);

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message }),
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.detail || payload.error || "Request failed");
    sessionId = payload.session_id;
    localStorage.setItem(sessionKey, sessionId);
    appendAssistantMessage(payload.response);
    renderInspector(payload.response);
  } catch (error) {
    appendSystemMessage(`Không thể gọi AI copilot: ${error.message}`);
  } finally {
    setBusy(false);
  }
});

function appendUserMessage(message) {
  const article = document.createElement("article");
  article.className = "message user";
  article.innerHTML = `<div class="bubble"></div>`;
  article.querySelector(".bubble").textContent = message;
  chatLog.appendChild(article);
  scrollChat();
}

function appendSystemMessage(message) {
  const article = document.createElement("article");
  article.className = "message assistant";
  article.innerHTML = `<div class="bubble"><pre class="answer"></pre></div>`;
  article.querySelector(".answer").textContent = message;
  chatLog.appendChild(article);
  scrollChat();
}

function appendAssistantMessage(result) {
  const node = assistantTemplate.content.firstElementChild.cloneNode(true);
  node.querySelector(".answer").textContent = result.answer;
  renderActions(node.querySelector(".next-actions"), result.next_actions || []);
  renderDrafts(node.querySelector(".drafts"), result.drafts || []);
  chatLog.appendChild(node);
  modelStatus.textContent = result.fallback_used ? "Fallback kiểm chứng" : "LLM JSON mode";
  scrollChat();
}

function renderActions(container, actions) {
  container.innerHTML = "";
  actions.forEach((action) => {
    const button = document.createElement("button");
    button.className = "action-btn";
    button.innerHTML = `<span>${escapeHtml(action.label)}</span><small>${escapeHtml(action.priority)}</small>`;
    button.title = action.rationale;
    button.addEventListener("click", () => {
      messageInput.value = action.label;
      messageInput.focus();
    });
    container.appendChild(button);
  });
}

function renderDrafts(container, drafts) {
  container.innerHTML = "";
  drafts.forEach((draft) => {
    const wrapper = document.createElement("section");
    wrapper.className = "draft";
    wrapper.innerHTML = `
      <header>
        <strong>${escapeHtml(draft.target_customer_name)}</strong>
        <span>${escapeHtml(draft.subject)}</span>
      </header>
      <textarea>${escapeHtml(draft.content)}</textarea>
      <div class="draft-toolbar">
        <button type="button">Duyệt</button>
        <button type="button" class="secondary">Tạo lại</button>
      </div>
    `;
    wrapper.querySelector(".secondary").addEventListener("click", () => {
      messageInput.value = `Tạo lại ${draft.type} cho ${draft.target_customer_name}`;
      messageInput.focus();
    });
    wrapper.querySelector("button").addEventListener("click", () => {
      wrapper.querySelector("button").textContent = "Đã duyệt";
    });
    container.appendChild(wrapper);
  });
}

function renderInspector(result) {
  const trace = result.trace || {};
  traceBox.innerHTML = `
    <div><strong>Intent:</strong> ${escapeHtml(result.intent)}</div>
    <div><strong>Confidence:</strong> ${Math.round((result.confidence || 0) * 100)}%</div>
    <div><strong>Retrieval:</strong> ${escapeHtml(trace.retrieval_summary || "")}</div>
    <div><strong>Validation:</strong> ${escapeHtml(trace.validation || "")}</div>
  `;

  const modules = new Set((result.mcp_actions || []).map((item) => item.module));
  moduleRail.querySelectorAll("span").forEach((item) => {
    item.classList.toggle("active", modules.has(item.textContent.trim()));
  });

  sourcesBox.innerHTML = "";
  (result.sources || []).forEach((source) => {
    const node = document.createElement("div");
    node.className = "source";
    node.innerHTML = `
      <strong>${escapeHtml(source.endpoint)} · ${escapeHtml(source.record_id)}</strong>
      <span>${escapeHtml(source.label)}</span>
      <small>${escapeHtml(source.fields.join(", "))}</small>
    `;
    sourcesBox.appendChild(node);
  });
}

function setBusy(isBusy) {
  chatForm.querySelector("button").disabled = isBusy;
  chatForm.querySelector("button").textContent = isBusy ? "Đang xử lý" : "Gửi";
}

function scrollChat() {
  chatLog.scrollTop = chatLog.scrollHeight;
}

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

appendSystemMessage("Chào RM. Tôi đã sẵn sàng truy xuất CRM context, lập kế hoạch hành động và tạo draft cần duyệt.");
