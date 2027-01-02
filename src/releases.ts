export type ReleaseChannel = 'github' | 'gitcode'

export interface ReleaseEntry {
  tag: string
  title: string
  notes: string
  publishedAt: string | null
  url: string
  prerelease: boolean
}

export interface ReleaseLog {
  channel: ReleaseChannel
  label: string
  repository: string
  sourceUrl: string
  fetchedAt: string
  stale: boolean
  releases: ReleaseEntry[]
}

export const releaseChannels: { id: ReleaseChannel; label: string }[] = [
  { id: 'github', label: 'GitHub' },
  { id: 'gitcode', label: 'GitCode' },
]

export function isReleaseChannel(value: unknown): value is ReleaseChannel {
  return value === 'github' || value === 'gitcode'
}

export type ReleaseLogErrorCode = 'network' | 'response' | 'server' | 'invalid'

export class ReleaseLogError extends Error {
  code: ReleaseLogErrorCode
  constructor(code: ReleaseLogErrorCode, detail?: string) {
    super(detail ?? code)
    this.name = 'ReleaseLogError'
    this.code = code
  }
}

function isReleaseEntry(value: unknown): value is ReleaseEntry {
  if (!value || typeof value !== 'object') return false
  const item = value as Record<string, unknown>
  return typeof item.tag === 'string' && typeof item.title === 'string' &&
    typeof item.notes === 'string' && typeof item.url === 'string' &&
    typeof item.prerelease === 'boolean' &&
    (typeof item.publishedAt === 'string' || item.publishedAt === null)
}

function isReleaseLog(value: unknown): value is ReleaseLog {
  if (!value || typeof value !== 'object') return false
  const log = value as Record<string, unknown>
  return isReleaseChannel(log.channel) && typeof log.label === 'string' &&
    typeof log.repository === 'string' && typeof log.sourceUrl === 'string' &&
    typeof log.fetchedAt === 'string' && typeof log.stale === 'boolean' &&
    Array.isArray(log.releases) && log.releases.every(isReleaseEntry)
}

export async function fetchReleaseLog(
  channel: ReleaseChannel,
  options: { signal?: AbortSignal } = {},
): Promise<ReleaseLog> {
  const query = new URLSearchParams({ channel })
  let response: Response
  try {
    response = await fetch(`/api/download/log?${query}`, {
      method: 'POST',
      headers: { Accept: 'application/json' },
      signal: options.signal,
    })
  } catch (error) {
    if (error && typeof error === 'object' && 'name' in error && error.name === 'AbortError') throw error
    throw new ReleaseLogError('network')
  }
  let payload: unknown
  try {
    payload = await response.json()
  } catch {
    throw new ReleaseLogError('response')
  }
  if (!response.ok) {
    const detail = payload && typeof payload === 'object' && 'message' in payload
      ? String(payload.message)
      : undefined
    throw new ReleaseLogError('server', detail)
  }
  if (!isReleaseLog(payload)) throw new ReleaseLogError('invalid')
  return payload
}

const simplifiedMarker = /^简体(?:中文)?\s*[:：]\s*/u
const traditionalMarker = /^繁體(?:中文)?\s*[:：]\s*/u
const cjk = /[\u3400-\u9fff]/u
const simplifiedOnly = new Set(Array.from('这为个来与时会说们还经开关应实际线台湾网页实现资设钥载录启点击选择历从体华语读写让给过进远运达适错误务张长门问间闻队难风飞饭马验权欢岁师带帮广库废归当态总爱战户报担拥挂换损据摆无显晓术机条杨树样档桥梦检楼欧步残毁气汇汉汤沟没测济浓涂润涩渐温满滤灭灯灵点炼热爱爷牵犹独狮获环电画畅疗盘着研发变叠睁码确离积称稳穷窗竞笔类紧组细终结络绝统继绩续维综绿缩罗置联职脑脱腾舰节艺芜苏营萧蓝虑虽蚁补装规视览觉计订认讨训议讯记讲论许访证评识诉词译试诗诚话诞询该详误请读课谁调谈谊谅诸')) 
const traditionalOnly = new Set(Array.from('這為個來與時會說們還經開關應實際線臺灣網頁實現資設鑰載錄啟點擊選擇歷從體華語讀寫讓給過進遠運達適錯誤務張長門問間聞隊難風飛飯馬驗權歡歲師帶幫廣庫廢歸當態總愛戰戶報擔擁掛換損據擺無顯曉術機條楊樹樣檔橋夢檢樓歐步殘毀氣匯漢湯溝沒測濟濃塗潤澀漸溫滿濾滅燈靈點煉熱愛爺牽猶獨獅獲環電畫暢療盤著研發變疊睜碼確離積稱穩窮窗競筆類緊組細終結絡絕統繼績續維綜綠縮羅置聯職腦脫騰艦節藝蕪蘇營蕭藍慮雖蟻補裝規視覽覺計訂認討訓議訊記講論許訪證評識訴詞譯試詩誠話誕詢該詳誤請讀課誰調談誼諒諸'))

function commonNote(paragraph: string) {
  return /[\u3400-\u9fff]/u.test(paragraph) && /[A-Za-z]/.test(paragraph) && paragraph.includes(' / ')
}

function classifyUnmarked(paragraph: string): 'en' | 'zh-CN' | 'zh-TW' {
  if (!cjk.test(paragraph)) return 'en'
  let simplified = 0
  let traditional = 0
  for (const character of paragraph) {
    if (traditionalOnly.has(character)) traditional++
    if (simplifiedOnly.has(character)) simplified++
  }
  return traditional > simplified ? 'zh-TW' : 'zh-CN'
}

function localizeCommonNote(paragraph: string, language: Locale) {
  const parts = paragraph.split(' / ')
  if (parts.length < 2) return paragraph
  if (language === 'en') return parts[0]!
  if (parts.length >= 3) return parts[language === 'zh-CN' ? 1 : 2]!
  return parts[1]!
}

/**
 * Release notes on both channels contain English, Simplified and Traditional
 * sections. Markers are stripped and only the active site language is kept.
 * Older notes omit markers, so those sections are classified by script.
 */
export function localizeReleaseNotes(notes: string, language: Locale) {
  const paragraphs = notes.replace(/\r\n?/g, '\n').split(/\n\s*\n/).map(part => part.trim()).filter(Boolean)
  const buckets: Record<Locale, string[]> = { en: [], 'zh-CN': [], 'zh-TW': [] }
  const shared: string[] = []
  let languageState: Locale = 'en'
  let marked = false
  for (const paragraph of paragraphs) {
    if (commonNote(paragraph)) {
      shared.push(paragraph)
      continue
    }
    const simplified = simplifiedMarker.exec(paragraph)
    if (simplified) {
      marked = true
      languageState = 'zh-CN'
      const rest = paragraph.slice(simplified[0].length).trim()
      if (rest) buckets['zh-CN'].push(rest)
      continue
    }
    const traditional = traditionalMarker.exec(paragraph)
    if (traditional) {
      marked = true
      languageState = 'zh-TW'
      const rest = paragraph.slice(traditional[0].length).trim()
      if (rest) buckets['zh-TW'].push(rest)
      continue
    }
    if (marked) buckets[languageState].push(paragraph)
    else buckets[classifyUnmarked(paragraph)].push(paragraph)
  }
  const joined = (parts: string[]) => parts.join('\n\n').trim()
  const english = joined(buckets.en)
  const simplified = joined(buckets['zh-CN'])
  const traditional = joined(buckets['zh-TW'])
  const finish = (language: Locale, specific: string, fallback: string) => {
    const common = joined(shared.map(paragraph => localizeCommonNote(paragraph, language)))
    return [specific || fallback, common].filter(Boolean).join('\n\n')
  }
  const output: Record<Locale, string> = {
    en: finish('en', english, simplified || traditional),
    'zh-CN': finish('zh-CN', simplified, traditional || english),
    'zh-TW': finish('zh-TW', traditional, simplified || english),
  }
  return output[language] || joined(paragraphs)
}
import type { Locale } from './i18n'
