<script setup>
import { onMounted, ref, watch } from "vue";
import { describeError, fetchJson, sessionKey, setSession } from "./api";

const isEmbedded = window.self !== window.top;
const status = ref("Conectando...");
const online = ref(false);

const authenticated = ref(false);
const checking = ref(false);
const password = ref("");
const error = ref("");

watch(sessionKey, (key) => {
  if (!key && authenticated.value) {
    authenticated.value = false;
    error.value = "La sesión terminó. Introduce la clave nuevamente.";
  }
}, { flush: "sync" });

async function login(key) {
  checking.value = true;
  error.value = "";
  setSession(key);
  const result = await fetchJson("/api/auth");
  authenticated.value = result.ok;
  if (!result.ok) {
    setSession("");
    error.value = describeError(result.data);
  }
  password.value = "";
  checking.value = false;
}

function logout() {
  authenticated.value = false;
  setSession("");
  error.value = "";
}

onMounted(async () => {
  if (sessionKey.value) login(sessionKey.value);
  const result = await fetchJson("/api/health");
  online.value = result.ok && result.data.status === "ok";
  status.value = online.value ? "API activa · " + result.data.environment : "Sin conexión";
});
</script>

<template>
  <header>
    <div class="container header">
      <RouterLink class="brand" to="/">CUN · Cursos y Tutorías</RouterLink>

      <nav v-if="authenticated" aria-label="Vistas del sistema">
        <RouterLink to="/">Inicio</RouterLink>
        <RouterLink to="/cursos">Cursos</RouterLink>
        <RouterLink to="/cursos/nuevo">Nuevo curso</RouterLink>
        <RouterLink to="/tutorias">Tutorías</RouterLink>
        <RouterLink to="/acerca">Acerca de</RouterLink>
        <RouterLink v-if="!isEmbedded" to="/presentacion">Presentación</RouterLink>
      </nav>

      <span class="status" :class="{ online }">{{ status }}</span>
      <a v-if="authenticated" href="/docs" target="_blank" rel="noreferrer">Swagger</a>
      <button v-if="authenticated" class="secondary small" @click="logout">Cerrar sesión</button>
    </div>
  </header>

  <main class="container" :class="{ 'presentation-container': $route.name === 'presentacion' && authenticated }">
    <RouterView v-if="authenticated" :key="$route.fullPath" />
    <section v-else class="login">
      <h1>Acceso al sistema</h1>
      <p class="muted">Introduce la API key proporcionada por el administrador.</p>
      <form @submit.prevent="login(password)">
        <label>
          API key
          <input v-model="password" type="password" required autocomplete="current-password"
                 :disabled="checking" :aria-invalid="!!error" />
        </label>
        <p v-if="error" class="alert error-alert" role="alert">{{ error }}</p>
        <button :disabled="checking">{{ checking ? "Verificando..." : "Ingresar" }}</button>
      </form>
    </section>
  </main>

  <footer class="container">ACA Desarrollo Web · Vue 3 + FastAPI + uv</footer>
</template>
