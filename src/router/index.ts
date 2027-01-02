import { createRouter, createWebHistory, createMemoryHistory } from 'vue-router'
import AboutPage from '@/pages/AboutPage.vue'
import DownloadPage from '@/pages/DownloadPage.vue'
import TutorialPage from '@/pages/TutorialPage.vue'

const router = createRouter({
  history: location.protocol === 'file:' ? createMemoryHistory() : createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', children: [] },
    { path: '/about', name: 'about', component: AboutPage, meta: { heading: '关于 JimmCL' } },
    { path: '/tutorial', name: 'tutorial', component: TutorialPage, meta: { heading: '开始使用' } },
    { path: '/download', name: 'download', component: DownloadPage, meta: { heading: '下载 JimmCL' } },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.afterEach(to => {
  document.title = to.meta.heading ? String(to.meta.heading) : 'JimmCL · Minecraft 启动器'
})

export default router
