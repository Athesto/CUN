<script setup>
import { computed, onMounted, ref } from "vue";
import { api, describeError } from "../api";

const cursos = ref([]);
const tutorias = ref([]);
const loading = ref(true);
const error = ref("");
const cursosPorId = computed(() => Object.fromEntries(cursos.value.map(curso => [curso.id, curso])));
const proximas = computed(() => {
  const hoy = new Date();
  const fechaLocal = [hoy.getFullYear(), String(hoy.getMonth() + 1).padStart(2, "0"), String(hoy.getDate()).padStart(2, "0")].join("-");
  return tutorias.value.filter(tutoria => tutoria.fecha >= fechaLocal)
    .sort((a, b) => a.fecha.localeCompare(b.fecha));
});
const cupos = computed(() => cursos.value.reduce((total, curso) => total + curso.cupo, 0));

function formatoFecha(fecha) {
  return new Intl.DateTimeFormat("es-CO", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" })
    .format(new Date(fecha + "T00:00:00Z"));
}

async function cargarResumen() {
  loading.value = true;
  error.value = "";
  const [cursosResult, tutoriasResult] = await Promise.all([
    api.get("/api/cursos"),
    api.get("/api/tutorias"),
  ]);
  if (cursosResult.ok && tutoriasResult.ok) {
    cursos.value = cursosResult.data;
    tutorias.value = tutoriasResult.data;
  } else {
    error.value = describeError((!cursosResult.ok ? cursosResult : tutoriasResult).data);
  }
  loading.value = false;
}

onMounted(cargarResumen);
</script>

<template>
  <div class="dashboard">
    <section class="dashboard-hero">
      <div>
        <p class="eyebrow">Gestión académica</p>
        <h1>Organiza tus cursos y tutorías.</h1>
        <p>Consulta la oferta académica, administra los cupos de los cursos y programa sesiones de acompañamiento en un solo lugar.</p>
        <div class="row">
          <RouterLink class="button-link" to="/cursos/nuevo">+ Crear curso</RouterLink>
          <RouterLink class="button-link secondary-link" to="/tutorias">Programar tutoría</RouterLink>
        </div>
      </div>
      <div class="hero-aside">
        <span class="hero-aside-title">Tu flujo de trabajo</span>
        <ol class="workflow">
          <li><span>1</span><div><strong>Registra un curso</strong><small>Nombre, código, docente y cupo.</small></div></li>
          <li><span>2</span><div><strong>Programa una tutoría</strong><small>Elige el curso, tutor y fecha.</small></div></li>
          <li><span>3</span><div><strong>Consulta y actualiza</strong><small>Mantén la información al día.</small></div></li>
        </ol>
      </div>
    </section>

    <p v-if="error" class="alert error-alert" role="alert">
      No pudimos cargar el resumen. {{ error }}
      <button class="secondary small" @click="cargarResumen">Reintentar</button>
    </p>

    <div class="summary-grid" aria-label="Resumen académico" :aria-busy="loading">
      <RouterLink class="summary-card" to="/cursos">
        <span>Cursos registrados</span>
        <strong>{{ loading || error ? "—" : cursos.length }}</strong>
        <small>Ver catálogo →</small>
      </RouterLink>
      <RouterLink class="summary-card" to="/tutorias">
        <span>Tutorías registradas</span>
        <strong>{{ loading || error ? "—" : tutorias.length }}</strong>
        <small>Ver tutorías →</small>
      </RouterLink>
      <RouterLink class="summary-card" to="/cursos">
        <span>Cupos de cursos</span>
        <strong>{{ loading || error ? "—" : cupos }}</strong>
        <small>Consultar capacidad →</small>
      </RouterLink>
    </div>

    <div class="dashboard-panels">
      <section>
        <div class="section-head">
          <h2>Próximas tutorías</h2>
          <RouterLink to="/tutorias">Ver todas →</RouterLink>
        </div>
        <p v-if="loading" class="muted">Cargando tutorías…</p>
        <p v-else-if="error" class="muted">Resumen no disponible.</p>
        <p v-else-if="!proximas.length" class="muted">No hay tutorías próximas. Puedes programar una desde el módulo de tutorías.</p>
        <ul v-else class="dashboard-list">
          <li v-for="tutoria in proximas.slice(0, 4)" :key="tutoria.id">
            <span class="list-symbol" aria-hidden="true">◷</span>
            <div><strong>{{ cursosPorId[tutoria.curso_id]?.nombre || "Curso " + tutoria.curso_id }}</strong><small>{{ tutoria.tutor }} · {{ formatoFecha(tutoria.fecha) }}</small></div>
            <RouterLink :to="{ path: '/tutorias', query: { curso_id: tutoria.curso_id } }" :aria-label="'Ver tutorías de ' + (cursosPorId[tutoria.curso_id]?.nombre || tutoria.curso_id)">→</RouterLink>
          </li>
        </ul>
      </section>
      <section>
        <div class="section-head">
          <h2>Catálogo de cursos</h2>
          <RouterLink to="/cursos">Ver todos →</RouterLink>
        </div>
        <p v-if="loading" class="muted">Cargando cursos…</p>
        <p v-else-if="error" class="muted">Resumen no disponible.</p>
        <p v-else-if="!cursos.length" class="muted">Todavía no hay cursos registrados.</p>
        <ul v-else class="dashboard-list">
          <li v-for="curso in cursos.slice(0, 4)" :key="curso.id">
            <span class="list-symbol course-symbol" aria-hidden="true">{{ curso.nombre.slice(0, 1) }}</span>
            <div><strong>{{ curso.nombre }}</strong><small>{{ curso.codigo }} · {{ curso.docente || "Docente por asignar" }}</small></div>
            <RouterLink :to="'/cursos/' + curso.id + '/editar'" :aria-label="'Editar ' + curso.nombre">→</RouterLink>
          </li>
        </ul>
      </section>
    </div>
  </div>
</template>
