<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { api, describeError } from "../api";

const route = useRoute();
const router = useRouter();

const cursos = ref([]);
const tutorias = ref([]);
const loading = ref(false);
const saving = ref(false);
const error = ref("");
const aviso = ref("");
const errors = ref({});
const filtros = reactive({
  curso_id: typeof route.query.curso_id === "string" ? route.query.curso_id : "",
  q: "",
});
const form = reactive({
  id: null,
  curso_id: "",
  fecha: "",
  tutor: "",
  cupo: 5,
});

const editing = computed(() => form.id !== null);
const cursosPorId = computed(() =>
  Object.fromEntries(cursos.value.map((curso) => [String(curso.id), curso])),
);

function etiquetaCurso(cursoId) {
  const curso = cursosPorId.value[String(cursoId)];
  return curso ? `${curso.codigo} — ${curso.nombre}` : `Curso #${cursoId}`;
}

async function cargarCursos() {
  const response = await api.get("/api/cursos");
  if (response.ok) {
    cursos.value = response.data;
  } else if (!error.value) {
    error.value = describeError(response.data);
  }
}

async function cargarTutorias() {
  loading.value = true;
  error.value = "";
  const params = new URLSearchParams();
  if (filtros.curso_id) params.set("curso_id", filtros.curso_id);
  if (filtros.q.trim()) params.set("q", filtros.q.trim());
  const query = params.toString();
  const response = await api.get("/api/tutorias" + (query ? `?${query}` : ""));
  loading.value = false;
  if (!response.ok) {
    error.value = describeError(response.data);
    tutorias.value = [];
    return;
  }
  tutorias.value = response.data;
}

function limpiarFormulario() {
  form.id = null;
  form.curso_id = filtros.curso_id || (cursos.value[0] ? String(cursos.value[0].id) : "");
  form.fecha = "";
  form.tutor = "";
  form.cupo = 5;
  errors.value = {};
}

function editar(tutoria) {
  form.id = tutoria.id;
  form.curso_id = String(tutoria.curso_id);
  form.fecha = tutoria.fecha;
  form.tutor = tutoria.tutor;
  form.cupo = tutoria.cupo;
  errors.value = {};
  aviso.value = "";
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function cancelarEdicion() {
  limpiarFormulario();
  error.value = "";
}

function filtrar() {
  aviso.value = "";
  if (filtros.curso_id) {
    router.replace({ path: "/tutorias", query: { curso_id: filtros.curso_id } });
  } else if (route.query.curso_id) {
    router.replace("/tutorias");
  }
  cargarTutorias();
}

function limpiarFiltros() {
  filtros.curso_id = "";
  filtros.q = "";
  filtrar();
}

function validar() {
  const errores = {};
  if (!form.curso_id) errores.curso_id = "Selecciona un curso.";
  if (!form.fecha) errores.fecha = "La fecha es obligatoria.";
  const tutor = form.tutor.trim();
  if (tutor.length < 2 || tutor.length > 100) {
    errores.tutor = "El tutor debe tener entre 2 y 100 caracteres.";
  }
  const cupo = Number(form.cupo);
  if (!Number.isInteger(cupo) || cupo < 1 || cupo > 200) {
    errores.cupo = "El cupo debe ser un entero entre 1 y 200.";
  }
  errors.value = errores;
  return Object.keys(errores).length === 0;
}

async function guardar() {
  error.value = "";
  aviso.value = "";
  if (!validar()) return;
  saving.value = true;
  const payload = {
    curso_id: Number(form.curso_id),
    fecha: form.fecha,
    tutor: form.tutor.trim(),
    cupo: Number(form.cupo),
  };
  const response = editing.value
    ? await api.put(`/api/tutorias/${form.id}`, payload)
    : await api.post("/api/tutorias", payload);
  saving.value = false;
  if (!response.ok) {
    error.value = describeError(response.data);
    return;
  }
  aviso.value = editing.value ? "Tutoría actualizada correctamente." : "Tutoría creada correctamente.";
  limpiarFormulario();
  await cargarTutorias();
}

async function eliminar(tutoria) {
  const confirmado = window.confirm(
    `¿Eliminar la tutoría de "${tutoria.tutor}" del ${tutoria.fecha}?`,
  );
  if (!confirmado) return;
  error.value = "";
  aviso.value = "";
  const response = await api.delete(`/api/tutorias/${tutoria.id}`);
  if (!response.ok) {
    error.value = describeError(response.data);
    return;
  }
  if (form.id === tutoria.id) limpiarFormulario();
  aviso.value = "Tutoría eliminada.";
  await cargarTutorias();
}

onMounted(async () => {
  await cargarCursos();
  limpiarFormulario();
  await cargarTutorias();
});
</script>

<template>
  <section>
    <div class="section-head">
      <div>
        <h1>Tutorías por curso</h1>
        <p>Relación 1:N entre cursos y tutorías, con fecha, tutor y cupo. Un curso con tutorías asociadas no se puede eliminar.</p>
      </div>
      <RouterLink class="button-link secondary-link" to="/cursos">Ver cursos</RouterLink>
    </div>

    <p v-if="aviso" class="alert success-alert">{{ aviso }}</p>
    <p v-if="error" class="alert error-alert">{{ error }}</p>

    <h2>{{ editing ? `Editar tutoría #${form.id}` : "Nueva tutoría" }}</h2>
    <p v-if="cursos.length === 0" class="muted">
      Primero debes <RouterLink to="/cursos/nuevo">crear un curso</RouterLink> para registrar tutorías.
    </p>
    <form v-else class="form-grid" novalidate @submit.prevent="guardar">
      <label>
        Curso
        <select v-model="form.curso_id" :aria-invalid="Boolean(errors.curso_id)">
          <option disabled value="">Selecciona un curso</option>
          <option v-for="curso in cursos" :key="curso.id" :value="String(curso.id)">
            {{ curso.codigo }} — {{ curso.nombre }}
          </option>
        </select>
        <small v-if="errors.curso_id" class="field-error">{{ errors.curso_id }}</small>
      </label>
      <label>
        Fecha
        <input v-model="form.fecha" type="date" :aria-invalid="Boolean(errors.fecha)">
        <small v-if="errors.fecha" class="field-error">{{ errors.fecha }}</small>
      </label>
      <label>
        Tutor
        <input v-model="form.tutor" maxlength="100" placeholder="Grace Hopper" :aria-invalid="Boolean(errors.tutor)">
        <small v-if="errors.tutor" class="field-error">{{ errors.tutor }}</small>
      </label>
      <label>
        Cupo
        <input v-model.number="form.cupo" type="number" min="1" max="200" :aria-invalid="Boolean(errors.cupo)">
        <small v-if="errors.cupo" class="field-error">{{ errors.cupo }}</small>
      </label>
      <div class="form-actions full">
        <button type="submit" :disabled="saving">
          {{ saving ? "Guardando..." : editing ? "Guardar cambios" : "Crear tutoría" }}
        </button>
        <button v-if="editing" type="button" class="secondary" @click="cancelarEdicion">Cancelar</button>
      </div>
    </form>
  </section>

  <section>
    <h2>Listado de tutorías</h2>
    <form class="filters" @submit.prevent="filtrar">
      <label>
        Curso
        <select v-model="filtros.curso_id">
          <option value="">Todos los cursos</option>
          <option v-for="curso in cursos" :key="curso.id" :value="String(curso.id)">
            {{ curso.codigo }} — {{ curso.nombre }}
          </option>
        </select>
      </label>
      <label>
        Buscar tutor
        <input v-model="filtros.q" type="search" maxlength="100" placeholder="Nombre del tutor">
      </label>
      <div class="filter-actions">
        <button type="submit" :disabled="loading">{{ loading ? "Cargando..." : "Filtrar" }}</button>
        <button type="button" class="secondary" @click="limpiarFiltros">Limpiar</button>
      </div>
    </form>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Curso</th>
            <th>Fecha</th>
            <th>Tutor</th>
            <th>Cupo</th>
            <th>Acciones</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="!loading && tutorias.length === 0">
            <td colspan="5" class="muted">No hay tutorías para mostrar.</td>
          </tr>
          <tr v-for="tutoria in tutorias" :key="tutoria.id">
            <td>{{ etiquetaCurso(tutoria.curso_id) }}</td>
            <td>{{ tutoria.fecha }}</td>
            <td>{{ tutoria.tutor }}</td>
            <td>{{ tutoria.cupo }}</td>
            <td class="actions">
              <button class="small secondary" type="button" @click="editar(tutoria)">Editar</button>
              <button class="small danger" type="button" @click="eliminar(tutoria)">Eliminar</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
