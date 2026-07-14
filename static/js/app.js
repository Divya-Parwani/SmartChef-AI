/**
 * ╔══════════════════════════════════════════════════════════╗
 * ║          SmartChef AI – Frontend Application JS          ║
 * ╚══════════════════════════════════════════════════════════╝
 */

"use strict";

/* ══════════════════════════════════════════
   STATE
══════════════════════════════════════════ */
const State = {
  activeView:        "chat",
  isDarkMode:        false,
  sidebarOpen:       true,
  typingTimeout:     null,
  timerInterval:     null,
  timerRunning:      false,
  timerPaused:       false,
  timerTotalSeconds: 0,
  timerRemaining:    0,
  timerName:         "",
  activeTimers:      [],       // multi-timer list
  stats: {
    recipes: 0,
    chats:   0,
    plans:   0,
  },
};

/* ══════════════════════════════════════════
   DOM SHORTCUTS
══════════════════════════════════════════ */
const $  = (id)  => document.getElementById(id);
const $$ = (sel) => document.querySelectorAll(sel);

/* ══════════════════════════════════════════
   HELPERS
══════════════════════════════════════════ */

/** Render markdown to HTML safely */
function renderMarkdown(text) {
  try {
    if (window.marked) {
      marked.setOptions({ breaks: true, gfm: true });
      return marked.parse(text);
    }
  } catch (_) {}
  // Plain fallback — convert newlines to <br>
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\n/g, "<br>");
}

/** Show a brief toast notification */
function showToast(msg, variant = "dark") {
  const toastEl = $("appToast");
  $("toastBody").textContent = msg;
  toastEl.className = `toast align-items-center text-bg-${variant} border-0`;
  const toast = bootstrap.Toast.getOrCreateInstance(toastEl, { delay: 3000 });
  toast.show();
}

/** Show/hide the loading overlay */
function setLoading(visible, text = "Chef Aria is thinking...") {
  const overlay = $("loadingOverlay");
  $("loadingText").textContent = text;
  overlay.classList.toggle("d-none", !visible);
}

/** Auto-resize a textarea as the user types */
function autoResize(el) {
  el.style.height = "auto";
  el.style.height = Math.min(el.scrollHeight, 120) + "px";
}

/** Scroll chat to the bottom */
function scrollChatBottom() {
  const container = $("chatMessages");
  container.scrollTop = container.scrollHeight;
}

/** Pad a number to two digits */
const pad = (n) => String(n).padStart(2, "0");

/** Format seconds as HH:MM:SS */
function formatTime(totalSec) {
  const h = Math.floor(totalSec / 3600);
  const m = Math.floor((totalSec % 3600) / 60);
  const s = totalSec % 60;
  return `${pad(h)}:${pad(m)}:${pad(s)}`;
}

/** Save/load user profile from localStorage */
function saveProfile() {
  const profile = {
    name:      $("pref-name").value,
    skill:     $("pref-skill").value,
    diet:      $("pref-diet").value,
    cuisine:   $("pref-cuisine").value,
    calories:  $("pref-calories").value,
    servings:  $("pref-servings").value,
    allergies: $("pref-allergies").value,
    dislikes:  $("pref-dislikes").value,
  };
  localStorage.setItem("smartchef_profile", JSON.stringify(profile));
  return profile;
}

function loadProfile() {
  try {
    const saved = localStorage.getItem("smartchef_profile");
    if (!saved) return null;
    return JSON.parse(saved);
  } catch (_) { return null; }
}

function loadStats() {
  try {
    const s = localStorage.getItem("smartchef_stats");
    if (s) Object.assign(State.stats, JSON.parse(s));
  } catch (_) {}
}

function saveStats() {
  localStorage.setItem("smartchef_stats", JSON.stringify(State.stats));
}

function bumpStat(key) {
  State.stats[key] = (State.stats[key] || 0) + 1;
  saveStats();
  updateStatsUI();
}

function updateStatsUI() {
  $("stat-recipes").textContent = State.stats.recipes || 0;
  $("stat-chats").textContent   = State.stats.chats   || 0;
  $("stat-plans").textContent   = State.stats.plans   || 0;
}

/* ══════════════════════════════════════════
   VIEW SWITCHING
══════════════════════════════════════════ */
const VIEW_TITLES = {
  chat:      '<i class="bi bi-chat-dots-fill"></i> Chef Chat',
  recipes:   '<i class="bi bi-journal-bookmark-fill"></i> Recipe Generator',
  mealplan:  '<i class="bi bi-calendar3-week-fill"></i> Meal Planner',
  shopping:  '<i class="bi bi-cart3"></i> Shopping List',
  nutrition: '<i class="bi bi-heart-pulse-fill"></i> Nutrition Analyzer',
  leftovers: '<i class="bi bi-recycle"></i> Leftover Chef',
  timer:     '<i class="bi bi-stopwatch-fill"></i> Cooking Timer',
  profile:   '<i class="bi bi-person-circle"></i> My Profile',
};

function switchView(viewId) {
  // Deactivate previous
  $$(".view").forEach(v  => v.classList.remove("active"));
  $$(".nav-item").forEach(n => n.classList.remove("active"));

  // Activate new
  const view = $(`view-${viewId}`);
  if (view) view.classList.add("active");

  const navItem = document.querySelector(`.nav-item[data-view="${viewId}"]`);
  if (navItem) navItem.classList.add("active");

  $("topbarTitle").innerHTML = VIEW_TITLES[viewId] || viewId;
  State.activeView = viewId;

  // On mobile close sidebar after navigation
  if (window.innerWidth < 768) {
    document.getElementById("sidebar").classList.remove("open");
  }
}

/* ══════════════════════════════════════════
   CHAT
══════════════════════════════════════════ */

/** Append a message bubble to the chat */
function appendMessage(role, text, time) {
  const container = $("chatMessages");
  const timestamp = time || new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  const isUser    = role === "user";

  const msgEl = document.createElement("div");
  msgEl.className = `message ${role}`;

  const avatar  = isUser ? "👤" : "👩‍🍳";
  const content  = isUser
    ? `<div class="msg-content">${escapeHtml(text)}</div>`
    : `<div class="msg-content">${renderMarkdown(text)}</div>`;

  msgEl.innerHTML = `
    <div class="msg-avatar">${avatar}</div>
    <div>
      ${content}
      <div class="msg-meta">${isUser ? "You" : window.SMARTCHEF.agentName} · ${timestamp}</div>
    </div>`;

  container.appendChild(msgEl);
  scrollChatBottom();
  return msgEl;
}

/** Basic HTML escape for user text */
function escapeHtml(str) {
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

/** Show animated typing indicator */
function showTypingIndicator() {
  const container = $("chatMessages");
  const el = document.createElement("div");
  el.className  = "message assistant";
  el.id         = "typingIndicator";
  el.innerHTML  = `
    <div class="msg-avatar">👩‍🍳</div>
    <div>
      <div class="typing-indicator">
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
      </div>
    </div>`;
  container.appendChild(el);
  scrollChatBottom();
}

function removeTypingIndicator() {
  const el = $("typingIndicator");
  if (el) el.remove();
}

/** Send chat message */
async function sendChatMessage(message) {
  if (!message.trim()) return;

  const input = $("chatInput");
  input.value = "";
  autoResize(input);

  // Hide quick prompts after first message
  $("quickPrompts").style.display = "none";

  appendMessage("user", message);
  showTypingIndicator();

  try {
    const res = await fetch("/api/chat", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ message }),
    });
    const data = await res.json();
    removeTypingIndicator();

    if (data.error) {
      appendMessage("assistant", `⚠️ ${data.error}`);
    } else {
      appendMessage("assistant", data.response, data.timestamp);
      bumpStat("chats");
    }
  } catch (err) {
    removeTypingIndicator();
    appendMessage("assistant", "⚠️ Connection error. Please make sure the server is running and try again.");
  }
}

/* ══════════════════════════════════════════
   RECIPE GENERATOR
══════════════════════════════════════════ */
async function generateRecipe() {
  const payload = {
    ingredients: $("rec-ingredients").value,
    diet:        $("rec-diet").value,
    mealType:    $("rec-mealtype").value,
    cuisine:     $("rec-cuisine").value,
    skill:       $("rec-skill").value,
    servings:    parseInt($("rec-servings").value) || 2,
    maxTime:     parseInt($("rec-time").value)     || 60,
    calories:    $("rec-calories").value,
    allergies:   $("rec-allergies").value,
  };

  setLoading(true, "Chef Aria is crafting your recipe...");
  try {
    const res  = await fetch("/api/recipe/generate", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify(payload),
    });
    const data = await res.json();
    setLoading(false);

    const container = $("recipeResult");
    if (data.recipe) {
      container.innerHTML = renderMarkdown(data.recipe);
      bumpStat("recipes");
      showToast("🍳 Recipe generated successfully!", "success");
    } else {
      container.innerHTML = `<div class="alert alert-danger">Error: ${data.error || "Unknown error"}</div>`;
    }
  } catch (err) {
    setLoading(false);
    $("recipeResult").innerHTML = `<div class="alert alert-danger">Connection error. Please try again.</div>`;
  }
}

/* ══════════════════════════════════════════
   MEAL PLANNER
══════════════════════════════════════════ */
async function generateMealPlan() {
  const payload = {
    diet:        $("mp-diet").value,
    calories:    parseInt($("mp-calories").value) || 2000,
    people:      parseInt($("mp-people").value)   || 2,
    budget:      $("mp-budget").value,
    preferences: $("mp-preferences").value,
  };

  setLoading(true, "Designing your personalized 7-day meal plan...");
  try {
    const res  = await fetch("/api/meal-plan", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify(payload),
    });
    const data = await res.json();
    setLoading(false);

    const container = $("mealPlanResult");
    if (data.plan) {
      container.innerHTML = renderMarkdown(data.plan);
      bumpStat("plans");
      showToast("📅 Meal plan created!", "success");
    } else {
      container.innerHTML = `<div class="alert alert-danger">Error: ${data.error || "Unknown error"}</div>`;
    }
  } catch (err) {
    setLoading(false);
    $("mealPlanResult").innerHTML = `<div class="alert alert-danger">Connection error. Please try again.</div>`;
  }
}

/* ══════════════════════════════════════════
   SHOPPING LIST
══════════════════════════════════════════ */
async function generateShoppingList() {
  const payload = {
    recipes:  $("sl-recipes").value,
    servings: parseInt($("sl-servings").value) || 4,
    budget:   $("sl-budget").value,
  };

  setLoading(true, "Building your smart shopping list...");
  try {
    const res  = await fetch("/api/shopping-list", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify(payload),
    });
    const data = await res.json();
    setLoading(false);

    const container = $("shoppingResult");
    if (data.list) {
      container.innerHTML = renderMarkdown(data.list);
      showToast("🛒 Shopping list ready!", "success");
    } else {
      container.innerHTML = `<div class="alert alert-danger">Error: ${data.error || "Unknown error"}</div>`;
    }
  } catch (err) {
    setLoading(false);
    $("shoppingResult").innerHTML = `<div class="alert alert-danger">Connection error. Please try again.</div>`;
  }
}

/* ══════════════════════════════════════════
   NUTRITION
══════════════════════════════════════════ */
async function analyzeNutrition() {
  const food = $("nut-food").value.trim();
  if (!food) { showToast("Please enter a food item or recipe to analyze.", "warning"); return; }

  setLoading(true, "Analyzing nutritional content...");
  try {
    const res  = await fetch("/api/nutrition", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ food }),
    });
    const data = await res.json();
    setLoading(false);

    const container = $("nutritionResult");
    if (data.analysis) {
      container.innerHTML = renderMarkdown(data.analysis);
      showToast("📊 Nutrition analysis complete!", "success");
    } else {
      container.innerHTML = `<div class="alert alert-danger">Error: ${data.error || "Unknown error"}</div>`;
    }
  } catch (err) {
    setLoading(false);
    $("nutritionResult").innerHTML = `<div class="alert alert-danger">Connection error. Please try again.</div>`;
  }
}

async function getSubstitutions() {
  const ingredient = $("sub-ingredient").value.trim();
  if (!ingredient) { showToast("Please enter an ingredient to replace.", "warning"); return; }

  setLoading(true, "Finding the best substitutes...");
  try {
    const res  = await fetch("/api/substitutions", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({
        ingredient,
        reason: $("sub-reason").value,
        recipe: $("sub-recipe").value,
      }),
    });
    const data = await res.json();
    setLoading(false);

    const container = $("substitutionResult");
    if (data.substitutions) {
      container.innerHTML = renderMarkdown(data.substitutions);
      showToast("🔄 Substitutions found!", "success");
    } else {
      container.innerHTML = `<div class="alert alert-danger">Error: ${data.error || "Unknown error"}</div>`;
    }
  } catch (err) {
    setLoading(false);
    $("substitutionResult").innerHTML = `<div class="alert alert-danger">Connection error. Please try again.</div>`;
  }
}

/* ══════════════════════════════════════════
   LEFTOVERS
══════════════════════════════════════════ */
async function getLeftoverRecipes() {
  const leftovers = $("lf-leftovers").value.trim();
  if (!leftovers) { showToast("Please enter your leftover ingredients.", "warning"); return; }

  setLoading(true, "Getting creative with your leftovers...");
  try {
    const res  = await fetch("/api/leftovers", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ leftovers, diet: $("lf-diet").value }),
    });
    const data = await res.json();
    setLoading(false);

    const container = $("leftoverResult");
    if (data.suggestions) {
      container.innerHTML = renderMarkdown(data.suggestions);
      bumpStat("recipes");
      showToast("♻️ Leftover recipe ideas ready!", "success");
    } else {
      container.innerHTML = `<div class="alert alert-danger">Error: ${data.error || "Unknown error"}</div>`;
    }
  } catch (err) {
    setLoading(false);
    $("leftoverResult").innerHTML = `<div class="alert alert-danger">Connection error. Please try again.</div>`;
  }
}

/* ══════════════════════════════════════════
   COOKING TIMER
══════════════════════════════════════════ */
function updateTimerDisplay() {
  const display = $("timerDisplay");
  display.textContent = formatTime(State.timerRemaining);
  if (State.timerRemaining <= 10 && State.timerRemaining > 0 && State.timerRunning) {
    display.classList.add("danger");
  } else {
    display.classList.remove("danger");
  }
}

function startTimer() {
  const h = parseInt($("timerHours").value)   || 0;
  const m = parseInt($("timerMinutes").value)  || 0;
  const s = parseInt($("timerSeconds").value)  || 0;
  const total = h * 3600 + m * 60 + s;

  if (total <= 0) { showToast("Please set a time greater than 0.", "warning"); return; }

  if (!State.timerPaused) {
    State.timerTotalSeconds = total;
    State.timerRemaining    = total;
    State.timerName         = $("timerName").value || "Timer";
  }

  State.timerRunning = true;
  State.timerPaused  = false;
  $("startTimerBtn").disabled = true;
  $("pauseTimerBtn").disabled = false;
  $("timerLabel").textContent = `⏳ ${State.timerName} running...`;

  State.timerInterval = setInterval(() => {
    if (State.timerRemaining <= 0) {
      clearInterval(State.timerInterval);
      State.timerRunning = false;
      $("startTimerBtn").disabled = false;
      $("pauseTimerBtn").disabled = true;
      $("timerDisplay").textContent = "00:00:00";
      $("timerDisplay").classList.remove("danger");
      $("timerLabel").textContent  = "✅ Time's up!";
      showToast(`⏰ ${State.timerName} is done!`, "warning");
      // Try browser notification
      if (Notification && Notification.permission === "granted") {
        new Notification("SmartChef AI", { body: `${State.timerName} is done! 🍳`, icon: "/static/icon.png" });
      }
      return;
    }
    State.timerRemaining--;
    updateTimerDisplay();
  }, 1000);
}

function pauseTimer() {
  if (!State.timerRunning) return;
  clearInterval(State.timerInterval);
  State.timerRunning = false;
  State.timerPaused  = true;
  $("startTimerBtn").disabled = false;
  $("startTimerBtn").innerHTML = '<i class="bi bi-play-fill"></i> Resume';
  $("pauseTimerBtn").disabled = true;
  $("timerLabel").textContent = "⏸ Paused";
}

function resetTimer() {
  clearInterval(State.timerInterval);
  State.timerRunning = false;
  State.timerPaused  = false;
  State.timerRemaining = 0;
  $("timerDisplay").textContent = "00:00:00";
  $("timerDisplay").classList.remove("danger");
  $("timerLabel").textContent = "Ready to cook!";
  $("startTimerBtn").disabled = false;
  $("startTimerBtn").innerHTML = '<i class="bi bi-play-fill"></i> Start';
  $("pauseTimerBtn").disabled = true;
}

function setQuickTimer(minutes) {
  $("timerHours").value   = 0;
  $("timerMinutes").value = minutes;
  $("timerSeconds").value = 0;
  State.timerPaused = false;
  resetTimer();
  startTimer();
}

/* ══════════════════════════════════════════
   PROFILE
══════════════════════════════════════════ */
function applyProfileToForms(profile) {
  if (!profile) return;
  if (profile.name)     { $("pref-name").value = profile.name; $("profile-display-name").textContent = profile.name; }
  if (profile.skill)    $("pref-skill").value    = profile.skill;
  if (profile.diet)     $("pref-diet").value      = profile.diet;
  if (profile.cuisine)  $("pref-cuisine").value   = profile.cuisine;
  if (profile.calories) $("pref-calories").value  = profile.calories;
  if (profile.servings) $("pref-servings").value  = profile.servings;
  if (profile.allergies)$("pref-allergies").value = profile.allergies;
  if (profile.dislikes) $("pref-dislikes").value  = profile.dislikes;

  // Pre-fill recipe generator with profile defaults
  if (profile.diet)     $("rec-diet").value       = profile.diet;
  if (profile.cuisine && $("rec-cuisine").querySelector(`option[value="${profile.cuisine}"]`)) {
    $("rec-cuisine").value = profile.cuisine;
  }
  if (profile.servings) $("rec-servings").value   = profile.servings;
  if (profile.allergies)$("rec-allergies").value  = profile.allergies;
}

/* ══════════════════════════════════════════
   DARK MODE
══════════════════════════════════════════ */
function applyTheme(dark) {
  document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
  $("themeIcon").className  = dark ? "bi bi-sun-fill" : "bi bi-moon-stars-fill";
  $("themeLabel").textContent = dark ? "Light Mode" : "Dark Mode";
  State.isDarkMode = dark;
  localStorage.setItem("smartchef_theme", dark ? "dark" : "light");
}

function toggleTheme() {
  applyTheme(!State.isDarkMode);
}

/* ══════════════════════════════════════════
   CLEAR CONVERSATION
══════════════════════════════════════════ */
async function clearConversation() {
  try {
    await fetch("/api/clear-conversation", { method: "POST" });
  } catch (_) {}

  const container = $("chatMessages");
  container.innerHTML = "";
  $("quickPrompts").style.display = "flex";

  // Re-add greeting
  appendMessage("assistant", window.SMARTCHEF.greeting);
  showToast("💬 Conversation cleared.", "success");
}

/* ══════════════════════════════════════════
   SIDEBAR TOGGLE
══════════════════════════════════════════ */
function toggleSidebar() {
  const sidebar = $("sidebar");
  const wrapper = document.querySelector(".main-wrapper");

  if (window.innerWidth < 768) {
    sidebar.classList.toggle("open");
  } else {
    sidebar.classList.toggle("collapsed");
    wrapper.classList.toggle("expanded");
  }
}

/* ══════════════════════════════════════════
   INIT
══════════════════════════════════════════ */
function init() {
  // Theme
  const savedTheme = localStorage.getItem("smartchef_theme");
  applyTheme(savedTheme === "dark");

  // Profile
  loadStats();
  updateStatsUI();
  const profile = loadProfile();
  applyProfileToForms(profile);

  // Greeting message
  appendMessage("assistant", window.SMARTCHEF.greeting);

  // Request notification permission
  if (Notification && Notification.permission === "default") {
    Notification.requestPermission();
  }

  // ── Event Listeners ──

  // Sidebar nav
  $$(".nav-item").forEach(item => {
    item.addEventListener("click", (e) => {
      e.preventDefault();
      switchView(item.dataset.view);
    });
  });

  // Sidebar toggle
  $("sidebarToggle").addEventListener("click", toggleSidebar);

  // Theme toggle
  $("themeToggle").addEventListener("click", toggleTheme);

  // Clear chat
  $("clearChatBtn").addEventListener("click", clearConversation);

  // Chat: send button
  $("sendBtn").addEventListener("click", () => {
    sendChatMessage($("chatInput").value);
  });

  // Chat: Enter key (Shift+Enter = newline)
  $("chatInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendChatMessage($("chatInput").value);
    }
  });

  // Chat: auto-resize input
  $("chatInput").addEventListener("input", function() { autoResize(this); });

  // Quick prompt buttons
  $$(".quick-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      sendChatMessage(btn.dataset.prompt);
    });
  });

  // Recipe generator
  $("generateRecipeBtn").addEventListener("click", generateRecipe);

  // Meal planner
  $("generateMealPlanBtn").addEventListener("click", generateMealPlan);

  // Shopping list
  $("generateShoppingBtn").addEventListener("click", generateShoppingList);

  // Nutrition
  $("analyzeNutritionBtn").addEventListener("click", analyzeNutrition);
  $("getSubstitutionsBtn").addEventListener("click", getSubstitutions);

  // Leftovers
  $("getLeftoverRecipesBtn").addEventListener("click", getLeftoverRecipes);

  // Timer controls
  $("startTimerBtn").addEventListener("click", startTimer);
  $("pauseTimerBtn").addEventListener("click", pauseTimer);
  $("resetTimerBtn").addEventListener("click", resetTimer);

  // Quick timer buttons
  $$(".quick-timer-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const mins = parseInt(btn.dataset.minutes);
      $("timerName").value = btn.textContent.replace("⏱", "").trim();
      setQuickTimer(mins);
    });
  });

  // Profile save
  $("saveProfileBtn").addEventListener("click", () => {
    const profile = saveProfile();
    applyProfileToForms(profile);
    const alert = $("profileSaveAlert");
    alert.classList.remove("d-none");
    $("profile-display-name").textContent = profile.name || "Home Cook";
    showToast("✅ Profile saved!", "success");
    setTimeout(() => alert.classList.add("d-none"), 4000);
  });

  // Close sidebar on mobile when clicking outside
  document.addEventListener("click", (e) => {
    if (window.innerWidth < 768) {
      const sidebar = $("sidebar");
      const toggle  = $("sidebarToggle");
      if (sidebar.classList.contains("open") &&
          !sidebar.contains(e.target) &&
          !toggle.contains(e.target)) {
        sidebar.classList.remove("open");
      }
    }
  });

  // Handle resize
  window.addEventListener("resize", () => {
    if (window.innerWidth >= 768) {
      $("sidebar").classList.remove("open");
      document.querySelector(".main-wrapper").classList.remove("expanded");
      $("sidebar").classList.remove("collapsed");
    }
  });
}

// Start the app when DOM is ready
document.addEventListener("DOMContentLoaded", init);
