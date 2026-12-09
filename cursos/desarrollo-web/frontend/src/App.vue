<script setup>
import { onMounted, ref } from "vue";
import { RouterLink, RouterView } from "vue-router";
import { getHealth } from "./services/api";

const health = ref(null);
const loading = ref(true);

onMounted(async () => {
  try {
    const res = await getHealth();
    if (res.ok) {
      health.value = res.data;
    }
  } catch {
    health.value = null;
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="shell">
    <header class="topbar">
      <div class="container topbar-inner">
        <RouterLink class="brand" to="/">
          <span class="brand-mark" aria-hidden="true">CUN</span>
          <div>
            <strong>Cursos y Tutorías</strong>
            <span class="brand-sub">Vue 3 + FastAPI + uv</span>
          </div>
        </RouterLink>

        <nav class="main-nav" aria-label="Vistas del sistema">
          <RouterLink to="/">Inicio</RouterLink>
          <RouterLink to="/cursos">Cursos</RouterLink>
          <RouterLink to="/cursos/nuevo">Nuevo Curso</RouterLink>
          <RouterLink to="/tutorias">Tutorías</RouterLink>
        </nav>

        <div class="topbar-meta">
          <span
            class="status-pill"
            :class="health?.status === 'ok' ? 'status-ok' : 'status-warn'"
          >
            <span class="status-dot" aria-hidden="true" />
            {{
              health?.status === "ok"
                ? `API activa · ${health.environment}`
                : loading
                  ? "Conectando..."
                  : "Sin conexión"
            }}
          </span>
          <a class="docs-link" href="/docs" target="_blank" rel="noreferrer">
            Swagger /docs
          </a>
        </div>
      </div>
    </header>

    <main class="container main-content">
      <RouterView />
    </main>

    <footer class="footer">
      <div class="container footer-inner">
        <span>ACA Desarrollo Web · CUN · Sistema de Gestión de Cursos y Tutorías</span>
        <span>Vue 3 + FastAPI + uv · Contenedor Docker :8000</span>
      </div>
    </footer>
  </div>
</template>
