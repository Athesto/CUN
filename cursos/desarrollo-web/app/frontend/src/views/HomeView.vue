<script setup>
import { onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { fetchJson, getHello } from "../services/api";

const nameInput = ref("CUN");
const apiResult = ref(null);
const loading = ref(false);

async function callHello() {
  loading.value = true;
  try {
    const query = new URLSearchParams({ name: nameInput.value.trim() || "Mundo" });
    const res = await getHello(nameInput.value);
    apiResult.value = { url: `/api/hello?${query.toString()}`, ...res };
  } catch (err) {
    apiResult.value = {
      url: "/api/hello",
      ok: false,
      status: 0,
      elapsedMs: 0,
      data: { error: err.message || "Error consultando la API" },
    };
  } finally {
    loading.value = false;
  }
}

async function callRaw(url) {
  loading.value = true;
  try {
    const res = await fetchJson(url);
    apiResult.value = { url, ...res };
  } catch (err) {
    apiResult.value = {
      url,
      ok: false,
      status: 0,
      elapsedMs: 0,
      data: { error: err.message || "Error de red" },
    };
  } finally {
    loading.value = false;
  }
}

onMounted(callHello);
</script>

<template>
  <section class="hero-card">
    <p class="eyebrow">Fase 1 completada · Migración a Vue 3 + uv</p>
    <h1>Sistema de Gestión de Cursos y Tutorías (CUN)</h1>
    <p class="lead">
      Base Full-Stack migrada a <strong>Vue 3 + Vue Router</strong> en el frontend y
      <strong>Python (FastAPI + uv)</strong> en el backend, lista para conectar las entidades
      relacionales <code>Cursos</code> y <code>Tutorías</code> en PostgreSQL / SQLite.
    </p>

    <div class="summary-grid">
      <RouterLink class="summary-item" to="/cursos">
        <span class="summary-kicker">Vista 02</span>
        <strong>Catálogo de Cursos</strong>
        <span>Listado, filtros y CRUD</span>
      </RouterLink>
      <RouterLink class="summary-item" to="/cursos/nuevo">
        <span class="summary-kicker">Vista 03</span>
        <strong>Formulario de Curso</strong>
        <span>Validaciones cliente + Pydantic</span>
      </RouterLink>
      <RouterLink class="summary-item" to="/tutorias">
        <span class="summary-kicker">Vista 04</span>
        <strong>Tutorías Relacionadas</strong>
        <span>Relación 1:N con cupos</span>
      </RouterLink>
    </div>
  </section>

  <section class="panel">
    <div class="panel-head">
      <div>
        <p class="eyebrow">Verificación en vivo</p>
        <h2>Conexión Vue 3 ↔ FastAPI</h2>
      </div>
      <div class="chip-row">
        <button type="button" class="chip" :disabled="loading" @click="callRaw('/api/health')">
          GET /api/health
        </button>
        <button
          type="button"
          class="chip chip-warn"
          :disabled="loading"
          @click="callRaw('/api/no-existe')"
        >
          Probar 404
        </button>
      </div>
    </div>

    <form class="api-form" @submit.prevent="callHello">
      <div class="input-group">
        <span class="input-prefix">GET /api/hello?name=</span>
        <input
          v-model="nameInput"
          type="text"
          maxlength="60"
          placeholder="CUN"
          required
          aria-label="Parámetro name"
        />
      </div>
      <button type="submit" class="btn-primary" :disabled="loading">
        {{ loading ? "Consultando..." : "Enviar" }}
      </button>
    </form>

    <div v-if="apiResult" class="result-box">
      <div class="result-bar">
        <span class="result-url">{{ apiResult.url }}</span>
        <div class="result-metrics">
          <span class="http-badge" :class="apiResult.ok ? 'http-ok' : 'http-err'">
            HTTP {{ apiResult.status || "ERR" }}
          </span>
          <span class="latency">{{ apiResult.elapsedMs }} ms</span>
        </div>
      </div>
      <pre><code>{{ JSON.stringify(apiResult.data, null, 2) }}</code></pre>
    </div>
  </section>
</template>
