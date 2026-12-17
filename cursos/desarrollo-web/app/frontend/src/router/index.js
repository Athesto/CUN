import { createRouter, createWebHistory } from "vue-router";
import HomeView from "../views/HomeView.vue";
import ModulePreviewView from "../views/ModulePreviewView.vue";

const routes = [
  {
    path: "/",
    name: "dashboard",
    component: HomeView,
  },
  {
    path: "/cursos",
    name: "cursos",
    component: ModulePreviewView,
    props: {
      eyebrow: "Vista 02 · Catálogo de Cursos",
      title: "Gestión de Cursos (Fase 3 y 4)",
      description:
        "Aquí se listarán los cursos desde PostgreSQL/SQLite con búsqueda, filtros por estado y acciones de edición o eliminación.",
      endpoints: ["GET /api/cursos", "DELETE /api/cursos/{id}"],
    },
  },
  {
    path: "/cursos/nuevo",
    name: "nuevo-curso",
    component: ModulePreviewView,
    props: {
      eyebrow: "Vista 03 · Formulario",
      title: "Crear o Editar Curso (Fase 3 y 4)",
      description:
        "Formulario responsivo con validaciones en cliente y servidor (código único, créditos, cupo máximo y docente responsable).",
      endpoints: ["POST /api/cursos", "PUT /api/cursos/{id}"],
    },
  },
  {
    path: "/tutorias",
    name: "tutorias",
    component: ModulePreviewView,
    props: {
      eyebrow: "Vista 04 · Entidad Relacionada",
      title: "Tutorías por Curso (Fase 3 y 4)",
      description:
        "Administración de tutorías asociadas a cada curso (relación 1:N) con fecha, modalidad, tutor y control de cupos.",
      endpoints: ["GET /api/cursos/{id}/tutorias", "POST /api/tutorias"],
    },
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
