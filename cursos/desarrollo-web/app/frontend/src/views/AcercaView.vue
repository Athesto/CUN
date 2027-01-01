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
    <p class="eyebrow">Proyecto académico · CUN</p>
    <h1>Acerca del proyecto</h1>
    <p class="intro-text">El Sistema de Gestión de Cursos y Tutorías busca centralizar la información académica para facilitar la organización del acompañamiento a estudiantes.</p>
    <p>Está dirigido a quienes administran cursos y coordinan tutorías. Permite consultar docentes, cupos y fechas, mantener los registros actualizados y evitar inconsistencias al eliminar cursos relacionados con tutorías.</p>
    <p class="muted">Actividad de Conocimiento Aplicado (ACA) · Desarrollo Web · Código del curso: 55507</p>
  </section>

  <section>
    <h2>Cómo usar la aplicación</h2>
    <ol class="guide-list">
      <li><RouterLink to="/cursos">Consulta los cursos</RouterLink> o registra uno con sus datos académicos.</li>
      <li><RouterLink to="/tutorias">Programa una tutoría</RouterLink> vinculada al curso correspondiente.</li>
      <li>Actualiza los registros y controla las sesiones desde el catálogo.</li>
    </ol>
  </section>

  <section>
    <h2>Equipo de desarrollo</h2>
    <ul class="team-list">
      <li>Gustavo Mejía</li>
      <li>Erika Cárdenas</li>
      <li>Andrea Ulloa</li>
      <li>Laura Bustamante</li>
    </ul>
    <p class="muted">Docente: Pedro Daniel Ospina Arias.</p>
  </section>

  <section>
    <h2>Documentación y sustentación</h2>
    <p>Vue 3 y FastAPI conectan la interfaz con PostgreSQL. Alembic administra las migraciones y PyTest comprueba las operaciones del sistema.</p>
    <div class="resource-links">
      <a href="https://github.com/Athesto/CUN/tree/main/cursos/desarrollo-web" target="_blank" rel="noreferrer"><strong>Repositorio y guía de uso ↗</strong><small>Propósito, instrucciones y documentación técnica.</small></a>
      <RouterLink to="/presentacion"><strong>Presentación del proyecto →</strong><small>Arquitectura, demostración y pruebas.</small></RouterLink>
      <a href="/docs" target="_blank" rel="noreferrer"><strong>Documentación de la API ↗</strong><small>Endpoints y modelos disponibles en Swagger.</small></a>
    </div>
    <details class="technical-check">
      <summary>Comprobar funcionamiento de la API</summary>
      <div class="row">
        <button :disabled="loading" @click="consult('/api/health')">Estado del servicio</button>
        <button :disabled="loading" @click="consult('/api/cursos')">Consultar cursos</button>
        <button :disabled="loading" @click="consult('/api/tutorias')">Consultar tutorías</button>
        <button :disabled="loading" class="secondary" @click="consult('/api/no-existe')">Probar error 404</button>
      </div>
      <div v-if="result" class="result" aria-live="polite">
        <div class="row">
          <code>{{ result.url }}</code>
          <strong :class="result.ok ? 'success' : 'error'">HTTP {{ result.status || "ERR" }}</strong>
          <span>{{ result.elapsedMs }} ms</span>
        </div>
        <pre>{{ JSON.stringify(result.data, null, 2) }}</pre>
      </div>
    </details>
  </section>
</template>
