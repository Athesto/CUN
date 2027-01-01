<script setup>
import { computed, onMounted, onUnmounted, ref } from "vue";
import { api } from "../api";

const slides = [
  { title: "Sistema de Gestión de Cursos y Tutorías", presenter: "Gustavo Mejía", seconds: 25 },
  { title: "Problema y objetivo", presenter: "Erika Cárdenas", seconds: 25 },
  { title: "Arquitectura del sistema", presenter: "Andrea Ulloa", seconds: 35 },
  { title: "Modelo de datos y seguridad", presenter: "Andrea Ulloa", seconds: 30 },
  { title: "Demostración en vivo", presenter: "Erika Cárdenas y Gustavo Mejía", seconds: 85 },
  { title: "Pruebas y control de errores", presenter: "Laura Bustamante", seconds: 45 },
  { title: "Despliegue y repositorio", presenter: "Gustavo Mejía", seconds: 20 },
  { title: "Conclusiones", presenter: "Laura Bustamante y equipo", seconds: 20 },
];

const index = ref(0);
const slide = computed(() => slides[index.value]);
const total = slides.reduce((sum, item) => sum + item.seconds, 0);
const planned = computed(() => slides.slice(0, index.value + 1).reduce((sum, item) => sum + item.seconds, 0));
const elapsed = ref(0);
const startedAt = ref(null);
const running = computed(() => startedAt.value !== null);
const deck = ref(null);
const fullscreen = ref(false);
const demoPath = ref("/cursos");
const demoRevision = ref(0);
const demoLinks = [
  { name: "Cursos", path: "/cursos" },
  { name: "Nuevo curso", path: "/cursos/nuevo" },
  { name: "Tutorías", path: "/tutorias" },
  { name: "Acerca de", path: "/acerca" },
];

function openDemo(path) {
  demoPath.value = path;
  demoRevision.value++;
}
const results = ref([]);
const testing = ref(false);
const fullscreenError = ref("");

function time(seconds) {
  return Math.floor(seconds / 60) + ":" + String(seconds % 60).padStart(2, "0");
}

function go(position) {
  index.value = Math.max(0, Math.min(slides.length - 1, position));
}

function tick() {
  if (running.value) elapsed.value = Math.floor((Date.now() - startedAt.value) / 1000);
}

function toggleTimer() {
  if (running.value) {
    tick();
    startedAt.value = null;
  } else {
    startedAt.value = Date.now() - elapsed.value * 1000;
  }
}

function restart() {
  startedAt.value = null;
  elapsed.value = 0;
  go(0);
}

async function toggleFullscreen() {
  fullscreenError.value = "";
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else if (deck.value?.requestFullscreen) await deck.value.requestFullscreen();
    else fullscreenError.value = "Usa el modo pantalla completa de tu navegador.";
  } catch {
    fullscreenError.value = "No se pudo activar la pantalla completa.";
  }
}

function fullscreenChanged() {
  fullscreen.value = document.fullscreenElement === deck.value;
}

function handleKey(event) {
  if (event.target.closest("input, textarea, select, [contenteditable]")) return;
  if (event.key === " " && event.target.closest("button, a")) return;
  if (["ArrowRight", "ArrowDown", "PageDown", " "].includes(event.key)) {
    event.preventDefault();
    go(index.value + 1);
  } else if (["ArrowLeft", "ArrowUp", "PageUp"].includes(event.key)) {
    event.preventDefault();
    go(index.value - 1);
  } else if (event.key === "Home") {
    event.preventDefault();
    go(0);
  } else if (event.key === "End") {
    event.preventDefault();
    go(slides.length - 1);
  }
}

async function runChecks() {
  testing.value = true;
  results.value = [];
  const checks = [
    { path: "/api/health", expected: 200 },
    { path: "/api/cursos", expected: 200 },
    { path: "/api/tutorias", expected: 200 },
    { path: "/api/no-existe", expected: 404 },
  ];
  for (const check of checks) {
    const response = await api.get(check.path);
    results.value.push({ ...check, actual: response.status, passed: response.status === check.expected });
  }
  testing.value = false;
}

let interval;
onMounted(() => {
  interval = window.setInterval(tick, 250);
  window.addEventListener("keydown", handleKey);
  document.addEventListener("fullscreenchange", fullscreenChanged);
  deck.value?.focus();
});

onUnmounted(() => {
  window.clearInterval(interval);
  window.removeEventListener("keydown", handleKey);
  document.removeEventListener("fullscreenchange", fullscreenChanged);
});
</script>

<template>
  <div ref="deck" class="deck" tabindex="-1">
    <div class="deck-toolbar">
      <RouterLink to="/" class="deck-back">← Inicio</RouterLink>
      <span class="deck-context">CUN · Sustentación ACA</span>
      <div class="deck-tools">
        <span class="deck-clock" :class="{ overtime: elapsed > total }">{{ time(elapsed) }} / {{ time(total) }}</span>
        <button class="deck-button" @click="toggleTimer">{{ running ? "Pausar" : elapsed ? "Continuar" : "Iniciar" }}</button>
        <button class="deck-button" @click="restart">Reiniciar</button>
        <button class="deck-button" @click="toggleFullscreen">{{ fullscreen ? "Salir de pantalla completa" : "Pantalla completa" }}</button>
      </div>
    </div>

    <div v-if="fullscreenError" class="deck-notice" role="alert">{{ fullscreenError }}</div>

    <article class="slide" :class="{ 'demo-slide': index === 4 }" :key="index">
      <div class="slide-meta">
        <span>{{ slide.presenter }}</span>
        <span>{{ time(planned - slide.seconds) }} – {{ time(planned) }}</span>
      </div>

      <template v-if="index === 0">
        <div class="slide-cover">
          <p class="slide-label">Desarrollo Web · CUN</p>
          <h1>{{ slide.title }}</h1>
          <p class="slide-lead">Aplicación web full-stack con validación y pruebas</p>
          <div class="slide-team">
            <span>Gustavo Mejía</span><span>Erika Cárdenas</span>
            <span>Andrea Ulloa</span><span>Laura Bustamante</span>
          </div>
          <p class="slide-detail">Docente Pedro Daniel Ospina Arias</p>
        </div>
      </template>

      <template v-else>
        <h1 class="slide-title">{{ slide.title }}</h1>

        <div v-if="index === 1" class="slide-columns">
          <div><p class="slide-label">Problema</p><h2>Información dispersa</h2><p>Organizar cursos y tutorías con un registro centralizado.</p></div>
          <div><p class="slide-label">Objetivo</p><h2>Gestión en un solo lugar</h2><p>Consultar, crear, modificar y eliminar registros con validación de datos.</p></div>
        </div>

        <div v-else-if="index === 2" class="slide-body">
          <div class="architecture" aria-label="Diagrama cliente-servidor">
            <div><strong>Navegador</strong><small>Vue 3 · Vue Router</small><small>api.js</small></div>
            <span aria-hidden="true">⇄</span>
            <div><strong>API REST</strong><small>FastAPI · Pydantic</small><small>main.py</small></div>
            <span aria-hidden="true">⇄</span>
            <div><strong>Persistencia</strong><small>SQLAlchemy · PostgreSQL</small><small>database.py · models.py</small></div>
          </div>
          <p class="slide-detail">HTTP / JSON · Migraciones con Alembic · SQLite en desarrollo local</p>
        </div>

        <div v-else-if="index === 3" class="slide-body">
          <div class="entity-diagram" aria-label="Relación uno a muchos entre cursos y tutorías">
            <div class="entity"><h2>Curso</h2><p><b>PK</b> id</p><p>código (único)</p><p>nombre · créditos · cupo · docente</p></div>
            <div class="relation"><strong>1 ─── N</strong><small>tiene</small></div>
            <div class="entity"><h2>Tutoría</h2><p><b>PK</b> id</p><p><b>FK</b> curso_id</p><p>fecha · tutor · cupo</p></div>
          </div>
          <p class="slide-detail">X-API-Key · Validación de entradas · HTTP 409 al borrar un curso con tutorías</p>
        </div>

        <div v-else-if="index === 4" class="demo-content">
          <div class="demo-controls">
            <button v-for="item in demoLinks" :key="item.path" class="deck-button" @click="openDemo(item.path)">{{ item.name }}</button>
            <span>CRUD real · datos del sistema</span>
          </div>
          <iframe :key="demoRevision" :src="demoPath" title="Demostración funcional de la aplicación" />
        </div>

        <div v-else-if="index === 5" class="slide-body">
          <div class="slide-columns">
            <div><p class="slide-label">PyTest</p><h2>Suite automatizada</h2><p>CRUD, validaciones, migraciones y seguridad.</p><code>./run.sh test</code><p class="slide-detail">Ejecutar en la terminal durante la sustentación.</p></div>
            <div><p class="slide-label">API REST</p><h2>Pruebas en vivo</h2><button class="deck-primary" :disabled="testing" @click="runChecks">{{ testing ? "Comprobando…" : "Comprobar endpoints" }}</button>
              <ul v-if="results.length" class="check-results" aria-live="polite">
                <li v-for="result in results" :key="result.path"><code>{{ result.path }}</code><strong :class="result.passed ? 'passed' : 'failed'">{{ result.passed ? "✓" : "✗" }} {{ result.actual || "Sin conexión" }} / {{ result.expected }}</strong></li>
              </ul>
            </div>
          </div>
        </div>

        <div v-else-if="index === 6" class="slide-body">
          <div class="architecture deployment">
            <div><strong>GitHub</strong><small>Código y pruebas</small></div><span aria-hidden="true">→</span>
            <div><strong>Docker</strong><small>Compila Vue y ejecuta FastAPI</small></div><span aria-hidden="true">→</span>
            <div><strong>Render</strong><small>Servicio web y PostgreSQL</small></div>
          </div>
          <div class="slide-links"><a href="https://github.com/Athesto/CUN/tree/main/cursos/desarrollo-web" target="_blank" rel="noreferrer">Repositorio ↗</a><a href="https://cun-desarrollo-web.onrender.com" target="_blank" rel="noreferrer">Aplicación desplegada ↗</a></div>
        </div>

        <div v-else class="slide-cover">
          <p class="slide-lead">Una solución web funcional de extremo a extremo.</p>
          <ul class="conclusions"><li>Integración frontend, API y base de datos.</li><li>Validación e integridad de los registros.</li><li>Acceso protegido y pruebas automatizadas.</li></ul>
          <h2>Gracias por su atención.</h2>
        </div>
      </template>
    </article>

    <div class="deck-footer">
      <button class="deck-button" :disabled="index === 0" @click="go(index - 1)">← Anterior</button>
      <div class="deck-progress">
        <button v-for="(item, i) in slides" :key="item.title" :aria-label="'Diapositiva ' + (i + 1) + ': ' + item.title" :aria-current="i === index ? 'step' : undefined" :class="{ current: i === index }" @click="go(i)">{{ i + 1 }}</button>
      </div>
      <span class="deck-counter">{{ index + 1 }} / {{ slides.length }}</span>
      <button class="deck-button" :disabled="index === slides.length - 1" @click="go(index + 1)">Siguiente →</button>
    </div>
  </div>
</template>

<style scoped>
.deck { --ink: #172a29; --accent: #0f766e; display: flex; flex-direction: column; min-height: 82vh; background: #e7eeeb; color: var(--ink); border-radius: 16px; padding: 12px; gap: 10px; outline: none; }
.deck:fullscreen { border-radius: 0; width: 100%; height: 100%; overflow: auto; }
.deck-toolbar, .deck-footer, .deck-tools, .demo-controls { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }
.deck-toolbar, .deck-footer { justify-content: space-between; }
.deck-back, .deck-context, .deck-counter, .deck-clock { font-size: .86rem; font-weight: 600; }
.deck-clock { font-variant-numeric: tabular-nums; }
.overtime { color: #b91c1c; }
.deck-button { background: #fff; color: var(--ink); border: 1px solid #c2d1cc; padding: .4rem .65rem; font-size: .85rem; cursor: pointer; }
.deck-button:disabled { cursor: default; }
.deck-primary { background: var(--accent); border-color: var(--accent); }
.slide { flex: 1; display: flex; flex-direction: column; min-height: 66vh; background: #fff; border: 1px solid #c2d1cc; border-radius: 10px; padding: clamp(18px, 4vw, 60px); gap: 20px; }
.slide-meta { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; color: #526760; font-size: .86rem; font-weight: 600; }
.slide-cover, .slide-body, .slide-columns { flex: 1; align-content: center; }
.slide-cover h1 { font-size: clamp(2rem, 5.3vw, 5.5rem); max-width: 16ch; letter-spacing: -.045em; line-height: 1.04; }
.slide-title { font-size: clamp(1.8rem, 3.7vw, 3.7rem); letter-spacing: -.035em; }
.slide-label { color: var(--accent); font-weight: 700; text-transform: uppercase; letter-spacing: .08em; font-size: .88rem; }
.slide-lead { font-size: clamp(1.2rem, 2.25vw, 2rem); max-width: 45ch; }
.slide-detail { color: #526760; font-size: clamp(.9rem, 1.3vw, 1.15rem); margin-top: 1rem; }
.slide-team { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; max-width: 680px; margin: 2rem 0; font-size: clamp(1rem, 1.65vw, 1.4rem); font-weight: 600; }
.slide-columns { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: clamp(16px, 4vw, 60px); align-items: start; }
.slide-columns > div { border-top: 3px solid var(--accent); padding-top: 1rem; }
.slide-columns h2, .conclusions { font-size: clamp(1.2rem, 2.3vw, 2rem); }
.slide-columns p { font-size: clamp(1rem, 1.6vw, 1.4rem); }
.architecture, .entity-diagram { display: flex; align-items: stretch; gap: 12px; }
.architecture > div, .entity { flex: 1; min-width: 0; border: 1px solid #b6ccc4; border-top: 4px solid var(--accent); background: #f5faf8; border-radius: 8px; padding: clamp(12px, 2vw, 24px); overflow-wrap: anywhere; }
.architecture strong { display: block; font-size: clamp(1.15rem, 2vw, 1.8rem); margin-bottom: 10px; }
.architecture small, .relation small { display: block; font-size: clamp(.85rem, 1.25vw, 1.1rem); }
.architecture > span, .relation { align-self: center; color: var(--accent); font-size: 1.5rem; text-align: center; white-space: nowrap; }
.entity h2 { color: var(--accent); }
.entity p { margin: .3rem 0; }
.demo-slide { padding: 14px; }
.demo-content { flex: 1; display: flex; flex-direction: column; gap: 10px; }
.demo-controls span { font-size: .85rem; color: #526760; }
.demo-content iframe { width: 100%; min-height: 440px; flex: 1; border: 1px solid #c2d1cc; border-radius: 8px; background: white; }
.check-results { padding: 0; list-style: none; margin: 1rem 0; }
.check-results li { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; border-bottom: 1px solid #dce7e2; padding: .4rem 0; }
.passed { color: #166534; } .failed { color: #b91c1c; }
.slide-links { display: flex; gap: 1.5rem; flex-wrap: wrap; margin-top: 2rem; font-weight: 600; }
.conclusions { padding-left: 1.5em; line-height: 1.6; }
.deck-progress { display: flex; gap: 5px; flex-wrap: wrap; }
.deck-progress button { background: white; color: var(--ink); border: 1px solid #c2d1cc; min-width: 32px; padding: .25rem .4rem; }
.deck-progress button.current { background: var(--accent); color: white; border-color: var(--accent); }
.deck-notice { color: #92400e; font-size: .9rem; }
@media (max-width: 650px) {
  .deck { min-height: 0; }
  .slide { min-height: 70vh; }
  .slide-columns, .slide-team { grid-template-columns: 1fr; }
  .architecture, .entity-diagram { flex-direction: column; }
  .architecture > span { transform: rotate(90deg); }
  .demo-content iframe { min-height: 600px; }
}
</style>
