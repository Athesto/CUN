<script setup>
import { RouterLink } from "vue-router";

defineProps({
  eyebrow: { type: String, required: true },
  title: { type: String, required: true },
  description: { type: String, required: true },
  endpoints: { type: Array, default: () => [] },
});
</script>

<template>
  <section class="panel">
    <p class="eyebrow">{{ eyebrow }}</p>
    <h1>{{ title }}</h1>
    <p class="lead">{{ description }}</p>

    <div v-if="endpoints.length" class="endpoint-list">
      <strong>Endpoints planificados para esta vista:</strong>
      <ul>
        <li v-for="ep in endpoints" :key="ep">
          <code>{{ ep }}</code>
        </li>
      </ul>
    </div>

    <div class="actions-row">
      <RouterLink class="btn-secondary" to="/">← Volver al inicio</RouterLink>
      <a class="btn-primary" href="/docs" target="_blank" rel="noreferrer">
        Ver Swagger /docs
      </a>
    </div>
  </section>
</template>
