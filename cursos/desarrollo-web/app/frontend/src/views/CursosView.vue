<script setup>
import { onMounted, reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { api, describeError } from "../api";

const route = useRoute();
const router = useRouter();

const cursos = ref([]);
const loading = ref(false);
const error = ref("");
const aviso = ref(typeof route.query.aviso === "string" ? route.query.aviso : "");
const filtros = reactive({ q: "", docente: "", creditos: "" });

async function cargar() {
  loading.value = true;
  error.value = "";
  const params = new URLSearchParams();
  if (filtros.q.trim()) params.set("q", filtros.q.trim());
  if (filtros.docente.trim()) params.set("docente", filtros.docente.trim());
  if (filtros.creditos) params.set("creditos", filtros.creditos);
  const query = params.toString();
  const response = await api.get("/api/cursos" + (query ? `?${query}` : ""));
  loading.value = false;
  if (!response.ok) {
    error.value = describeError(response.data);
    cursos.value = [];
    return;
  }
  cursos.value = response.data;
}

function limpiar() {
  filtros.q = "";
  filtros.docente = "";
  filtros.creditos = "";
  aviso.value = "";
  if (route.query.aviso) router.replace("/cursos");
  cargar();
}

async function eliminar(curso) {
  const confirmado = window.confirm(
    `¿Eliminar el curso "${curso.codigo} — ${curso.nombre}"? Solo se permite si no tiene tutorías asociadas.`,
  );
  if (!confirmado) return;
  error.value = "";
  aviso.value = "";
  const response = await api.delete(`/api/cursos/${curso.id}`);
  if (!response.ok) {
    error.value = describeError(response.data);
    return;
  }
  aviso.value = `Curso ${curso.codigo} eliminado.`;
  await cargar();
}

onMounted(cargar);
</script>

<template>
  <section>
    <div class="section-head">
      <div>
        <h1>Gestión de cursos</h1>
        <p>Consulta los cursos registrados, actualiza sus datos y accede a sus tutorías.</p>
      </div>
      <RouterLink class="button-link" to="/cursos/nuevo">+ Nuevo curso</RouterLink>
    </div>

    <form class="filters" @submit.prevent="cargar">
      <label>
        Buscar
        <input v-model="filtros.q" type="search" maxlength="100" placeholder="Código, nombre o docente">
      </label>
      <label>
        Docente
        <input v-model="filtros.docente" maxlength="100" placeholder="Nombre del docente">
      </label>
      <label>
        Créditos
        <input v-model="filtros.creditos" type="number" min="1" max="10" placeholder="Todos">
      </label>
      <div class="filter-actions">
        <button type="submit" :disabled="loading">{{ loading ? "Cargando..." : "Filtrar" }}</button>
        <button type="button" class="secondary" @click="limpiar">Limpiar</button>
      </div>
    </form>

    <p v-if="aviso" class="alert success-alert">{{ aviso }}</p>
    <p v-if="error" class="alert error-alert">{{ error }}</p>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Código</th>
            <th>Curso</th>
            <th>Créditos</th>
            <th>Cupo</th>
            <th>Docente</th>
            <th>Acciones</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="!loading && cursos.length === 0">
            <td colspan="6" class="muted">No encontramos cursos. Cambia los filtros o registra uno nuevo.</td>
          </tr>
          <tr v-for="curso in cursos" :key="curso.id">
            <td><span class="badge">{{ curso.codigo }}</span></td>
            <td><strong>{{ curso.nombre }}</strong></td>
            <td>{{ curso.creditos }}</td>
            <td>{{ curso.cupo }}</td>
            <td>{{ curso.docente || "Por asignar" }}</td>
            <td class="actions">
              <RouterLink :to="`/cursos/${curso.id}/editar`">Editar</RouterLink>
              <RouterLink :to="{ path: '/tutorias', query: { curso_id: curso.id } }">Tutorías</RouterLink>
              <button class="danger small" type="button" @click="eliminar(curso)">Eliminar</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
