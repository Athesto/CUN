<script setup>
import { computed, onMounted, reactive, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import { api, describeError } from "../api";

const route = useRoute();
const router = useRouter();

const form = reactive({
  codigo: "",
  nombre: "",
  creditos: 3,
  cupo: 30,
  docente: "",
});
const errors = ref({});
const serverError = ref("");
const loading = ref(false);
const saving = ref(false);

const editing = computed(() => route.params.id !== undefined);

function limpiarFormulario() {
  form.codigo = "";
  form.nombre = "";
  form.creditos = 3;
  form.cupo = 30;
  form.docente = "";
  errors.value = {};
  serverError.value = "";
}

async function cargarCurso() {
  limpiarFormulario();
  if (!editing.value) return;
  loading.value = true;
  const response = await api.get(`/api/cursos/${route.params.id}`);
  loading.value = false;
  if (!response.ok) {
    serverError.value = describeError(response.data);
    return;
  }
  Object.assign(form, {
    codigo: response.data.codigo,
    nombre: response.data.nombre,
    creditos: response.data.creditos,
    cupo: response.data.cupo,
    docente: response.data.docente,
  });
}

function validar() {
  const errores = {};
  const codigo = form.codigo.trim().toUpperCase();
  const nombre = form.nombre.trim();
  const docente = form.docente.trim();
  const creditos = Number(form.creditos);
  const cupo = Number(form.cupo);

  if (codigo.length < 2 || 20 < codigo.length) {
    errores.codigo = "El código debe tener entre 2 y 20 caracteres.";
  }
  if (nombre.length < 2 || 120 < nombre.length) {
    errores.nombre = "El nombre debe tener entre 2 y 120 caracteres.";
  }
  if (!Number.isInteger(creditos) || creditos < 1 || 10 < creditos) {
    errores.creditos = "Los créditos deben ser un entero entre 1 y 10.";
  }
  if (!Number.isInteger(cupo) || cupo < 1 || 500 < cupo) {
    errores.cupo = "El cupo debe ser un entero entre 1 y 500.";
  }
  if (docente.length < 2 || 100 < docente.length) {
    errores.docente = "El docente debe tener entre 2 y 100 caracteres.";
  }
  errors.value = errores;
  return Object.keys(errores).length === 0;
}

async function guardar() {
  serverError.value = "";
  if (!validar()) return;
  saving.value = true;
  const payload = {
    codigo: form.codigo.trim().toUpperCase(),
    nombre: form.nombre.trim(),
    creditos: Number(form.creditos),
    cupo: Number(form.cupo),
    docente: form.docente.trim(),
  };
  const response = editing.value
    ? await api.put(`/api/cursos/${route.params.id}`, payload)
    : await api.post("/api/cursos", payload);
  saving.value = false;
  if (!response.ok) {
    serverError.value = describeError(response.data);
    return;
  }
  await router.push({
    path: "/cursos",
    query: { aviso: editing.value ? "Curso actualizado correctamente." : "Curso creado correctamente." },
  });
}

onMounted(cargarCurso);
watch(() => route.params.id, cargarCurso);
</script>

<template>
  <section>
    <div class="section-head">
      <div>
        <h1>{{ editing ? "Editar curso" : "Crear curso" }}</h1>
        <p>Completa los datos validados por el formulario y por Pydantic. El código se normaliza a mayúsculas.</p>
      </div>
      <RouterLink class="button-link secondary-link" to="/cursos">← Volver al listado</RouterLink>
    </div>

    <p v-if="loading" class="muted">Cargando curso...</p>
    <p v-if="serverError" class="alert error-alert">{{ serverError }}</p>

    <form v-if="!loading" class="form-grid" novalidate @submit.prevent="guardar">
      <label>
        Código
        <input v-model="form.codigo" maxlength="20" placeholder="DW-101" autocapitalize="characters" :aria-invalid="Boolean(errors.codigo)">
        <small class="muted">Se guarda en mayúsculas y debe ser único sin distinguir mayúsculas.</small>
        <small v-if="errors.codigo" class="field-error">{{ errors.codigo }}</small>
      </label>
      <label>
        Nombre
        <input v-model="form.nombre" maxlength="120" placeholder="Desarrollo Web" :aria-invalid="Boolean(errors.nombre)">
        <small v-if="errors.nombre" class="field-error">{{ errors.nombre }}</small>
      </label>
      <label>
        Créditos
        <input v-model.number="form.creditos" type="number" min="1" max="10" :aria-invalid="Boolean(errors.creditos)">
        <small v-if="errors.creditos" class="field-error">{{ errors.creditos }}</small>
      </label>
      <label>
        Cupo
        <input v-model.number="form.cupo" type="number" min="1" max="500" :aria-invalid="Boolean(errors.cupo)">
        <small v-if="errors.cupo" class="field-error">{{ errors.cupo }}</small>
      </label>
      <label class="full">
        Docente responsable
        <input v-model="form.docente" maxlength="100" placeholder="Ada Lovelace" :aria-invalid="Boolean(errors.docente)">
        <small v-if="errors.docente" class="field-error">{{ errors.docente }}</small>
      </label>
      <div class="form-actions full">
        <button type="submit" :disabled="saving">
          {{ saving ? "Guardando..." : editing ? "Guardar cambios" : "Crear curso" }}
        </button>
        <RouterLink class="button-link secondary-link" to="/cursos">Cancelar</RouterLink>
      </div>
    </form>
  </section>
</template>
