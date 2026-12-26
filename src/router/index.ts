import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

const DEFAULT_TITLE = 'Jimm Craft Launcher'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'home',
    component: () => import('@/pages/HomePage.vue'),
    meta: { title: DEFAULT_TITLE },
  },
  {
    path: '/about',
    name: 'about',
    component: () => import('@/pages/AboutPage.vue'),
    meta: { title: `关于 - ${DEFAULT_TITLE}` },
  },
  {
    path: '/tutorial',
    name: 'tutorial',
    component: () => import('@/pages/TutorialPage.vue'),
    meta: { title: `教程 - ${DEFAULT_TITLE}` },
  },
  {
    path: '/download',
    name: 'download',
    component: () => import('@/pages/DownloadPage.vue'),
    meta: { title: `下载 - ${DEFAULT_TITLE}` },
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/',
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

router.afterEach((to) => {
  document.title = typeof to.meta.title === 'string' ? to.meta.title : DEFAULT_TITLE
})

export default router
