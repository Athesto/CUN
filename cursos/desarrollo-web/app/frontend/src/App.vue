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
  status.value = online.value ? "Servicio disponible" : "Sin conexión";
});
</script>

<template>
  <a class="skip-link" href="#main-content">Saltar al contenido</a>
  <header class="app-header">
    <div class="container header">
      <RouterLink class="brand" to="/">
        <span class="brand-mark" aria-hidden="true">C</span>
        <span><strong>Gestión académica</strong><small>CUN · Cursos y Tutorías</small></span>
      </RouterLink>
      <div class="header-actions">
        <span class="status" :class="{ online }"><span aria-hidden="true"></span>{{ status }}</span>
        <button v-if="authenticated" class="secondary small" @click="logout">Cerrar sesión</button>
      </div>
    </div>
    <div v-if="authenticated" class="container navigation-container">
      <nav aria-label="Vistas del sistema">
        <RouterLink to="/">Inicio</RouterLink>
        <RouterLink to="/cursos" :class="{ 'module-active': $route.path.startsWith('/cursos/') }">Cursos</RouterLink>
        <RouterLink to="/tutorias">Tutorías</RouterLink>
        <RouterLink to="/acerca">Acerca de</RouterLink>
        <RouterLink v-if="!isEmbedded" to="/presentacion">Presentación</RouterLink>
      </nav>
    </div>
  </header>

  <main id="main-content" class="container" :class="{ 'presentation-container': $route.name === 'presentacion' && authenticated }">
    <RouterView v-if="authenticated" :key="$route.fullPath" />
    <div v-else class="access-layout">
      <section class="access-intro">
        <p class="eyebrow">CUN · Desarrollo Web</p>
        <h1>Gestiona cursos y organiza tutorías.</h1>
        <p>Un espacio para consultar la oferta académica y coordinar sesiones de acompañamiento a estudiantes.</p>
        <ul>
          <li>Consulta cursos, docentes y cupos.</li>
          <li>Programa y actualiza tutorías por curso.</li>
          <li>Gestiona información académica desde el navegador.</li>
        </ul>
        <p class="access-note">Proyecto ACA · Acceso para usuarios autorizados</p>
      </section>

      <section class="login">
        <h2>Ingresa al sistema</h2>
        <p class="muted">Utiliza la clave de acceso que te proporcionó el equipo del proyecto.</p>
        <form @submit.prevent="login(password)">
          <label>
            Clave de acceso (API key)
            <input v-model="password" type="password" required autocomplete="current-password"
                   placeholder="Introduce tu clave" :disabled="checking" :aria-invalid="!!error" />
          </label>
          <p v-if="error" class="alert error-alert" role="alert">{{ error }}</p>
          <button :disabled="checking">{{ checking ? "Verificando..." : "Ingresar" }}</button>
        </form>
        <p class="muted access-note">Si aún no tienes una clave, solicítala al equipo responsable.</p>
      </section>
    </div>
  </main>

  <footer class="container app-footer">
    <span>ACA Desarrollo Web · CUN</span>
    <a href="https://github.com/Athesto/CUN/tree/main/cursos/desarrollo-web" target="_blank" rel="noreferrer">Guía del proyecto ↗</a>
  </footer>
</template>
