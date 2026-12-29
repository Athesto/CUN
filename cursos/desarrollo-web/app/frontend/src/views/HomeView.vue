<script setup>
import { ref } from "vue";
import { fetchJson } from "../api";

const result = ref(null);
const loading = ref(false);

async function consult(url) {
  loading.value = true;
  const response = await fetchJson(url);
  result.value = { url, ...response };
  loading.value = false;
}

</script>

<template>
  <section>
    <h1>Sistema de Gestión de Cursos y Tutorías (CUN)</h1>
    <p>Proyecto ACA con Vue 3, FastAPI y PostgreSQL: CRUD completo de cursos y tutorías.</p>

    <div class="grid">
      <RouterLink to="/cursos">Catálogo de cursos</RouterLink>
      <RouterLink to="/cursos/nuevo">Formulario de curso</RouterLink>
      <RouterLink to="/tutorias">Tutorías por curso</RouterLink>
      <a href="/docs" target="_blank" rel="noreferrer">Swagger / OpenAPI</a>
    </div>
  </section>

  <section>
    <h2>Probar la API</h2>
    <div class="row">
      <button :disabled="loading" @click="consult('/api/health')">GET /api/health</button>
      <button :disabled="loading" @click="consult('/api/cursos')">GET /api/cursos</button>
      <button :disabled="loading" @click="consult('/api/tutorias')">GET /api/tutorias</button>
      <button :disabled="loading" @click="consult('/api/no-existe')">Probar 404</button>
    </div>

    <div v-if="result" class="result">
      <div class="row">
        <code>{{ result.url }}</code>
        <strong :class="result.ok ? 'success' : 'error'">HTTP {{ result.status || "ERR" }}</strong>
        <span>{{ result.elapsedMs }} ms</span>
      </div>
      <pre>{{ JSON.stringify(result.data, null, 2) }}</pre>
    </div>
  </section>
</template>
