<script setup>
import { onMounted, ref } from "vue";
import { fetchJson } from "./api";

const status = ref("Conectando...");
const online = ref(false);

onMounted(async () => {
  const result = await fetchJson("/api/health");
  online.value = result.ok && result.data.status === "ok";
  status.value = online.value ? "API activa · " + result.data.environment : "Sin conexión";
});
</script>

<template>
  <header>
    <div class="container header">
      <RouterLink class="brand" to="/">CUN · Cursos y Tutorías</RouterLink>

      <nav aria-label="Vistas del sistema">
        <RouterLink to="/">Inicio</RouterLink>
        <RouterLink to="/cursos">Cursos</RouterLink>
        <RouterLink to="/cursos/nuevo">Nuevo curso</RouterLink>
        <RouterLink to="/tutorias">Tutorías</RouterLink>
      </nav>

      <span class="status" :class="{ online }">{{ status }}</span>
      <a href="/docs" target="_blank" rel="noreferrer">Swagger</a>
    </div>
  </header>

  <main class="container">
    <RouterView :key="$route.fullPath" />
  </main>

  <footer class="container">ACA Desarrollo Web · Vue 3 + FastAPI + uv</footer>
</template>
