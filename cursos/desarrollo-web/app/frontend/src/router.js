import { createRouter, createWebHistory } from "vue-router";

import HomeView from "./views/HomeView.vue";
import CursosView from "./views/CursosView.vue";
import TutoriasView from "./views/TutoriasView.vue";
import AcercaView from "./views/AcercaView.vue";
import CursoFormView from "./views/CursoFormView.vue";

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", name: "inicio", component: HomeView },
    { path: "/cursos", name: "cursos", component: CursosView },
    { path: "/cursos/nuevo", name: "nuevo-curso", component: CursoFormView },
    { path: "/cursos/:id/editar", name: "editar-curso", component: CursoFormView },
    { path: "/tutorias", name: "tutorias", component: TutoriasView },
    { path: "/acerca", name: "acerca", component: AcercaView },
  ],
});
