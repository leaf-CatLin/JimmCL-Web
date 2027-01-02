import { createRouter, createWebHistory, createMemoryHistory } from 'vue-router'
import { watch } from 'vue'
import AboutPage from '@/pages/AboutPage.vue'
import DownloadLogPage from '@/pages/DownloadLogPage.vue'
import DownloadPage from '@/pages/DownloadPage.vue'
import TutorialPage from '@/pages/TutorialPage.vue'
import { locale, t, type MessageKey } from '@/i18n'

const router = createRouter({
  history: location.protocol === 'file:' ? createMemoryHistory() : createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', children: [] },
    { path: '/about', name: 'about', component: AboutPage, meta: { headingKey: 'meta.about' } },
    { path: '/tutorial', name: 'tutorial', component: TutorialPage, meta: { headingKey: 'meta.tutorial' } },
    { path: '/download', name: 'download', component: DownloadPage, meta: { headingKey: 'meta.download' } },
    { path: '/download/log', name: 'download-log', component: DownloadLogPage, meta: { headingKey: 'meta.downloadLog' } },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

function updateTitle(headingKey?: unknown) {
  document.title = t((headingKey as MessageKey) ?? 'meta.home')
}

router.afterEach(to => updateTitle(to.meta.headingKey))
watch(locale, () => updateTitle(router.currentRoute.value.meta.headingKey))

export default router
