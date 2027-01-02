export type Platform = 'Windows' | 'macOS' | 'Linux'
export type Architecture = 'x64' | 'arm64'
export type DownloadOs = 'windows' | 'macos' | 'linux'
export type DownloadFormat = 'exe' | 'msi' | 'zip' | 'appimage' | 'deb' | 'rpm' | 'pkg.tar.zst' | 'dmg'

export interface DownloadAsset {
  name: string
  size: number
  format: DownloadFormat
  arch: Architecture | null
  downloadUrl: string
  checksumUrl: string | null
  upstreamUrl: string
}

export interface DownloadRelease {
  os: DownloadOs
  version: string
  name: string
  publishedAt: string | null
  releaseUrl: string
  source: 'github'
  cachedAt: string
  expiresAt: string
  ttlSeconds: number
  stale: boolean
  assets: DownloadAsset[]
}

export type DownloadInfoErrorCode = 'network' | 'response' | 'server' | 'invalid'

export class DownloadInfoError extends Error {
  code: DownloadInfoErrorCode
  constructor(code: DownloadInfoErrorCode, detail?: string) {
    super(detail ?? code)
    this.name = 'DownloadInfoError'
    this.code = code
  }
}

// Used only as the initial rail label until the live manifest has loaded.
export const releaseTag = 'v2.0.006'

export function detectPlatform(): Platform {
  if (typeof navigator === 'undefined') return 'Windows'
  if (/Mac/i.test(navigator.platform)) return 'macOS'
  if (/Linux/i.test(navigator.platform) && !/Android/i.test(navigator.userAgent)) return 'Linux'
  return 'Windows'
}

export function parsePlatform(value: unknown): Platform | null {
  if (typeof value !== 'string') return null
  switch (value.trim().toLowerCase()) {
    case 'windows':
    case 'win':
    case 'win32':
      return 'Windows'
    case 'macos':
    case 'mac':
    case 'osx':
    case 'darwin':
      return 'macOS'
    case 'linux':
      return 'Linux'
    default:
      return null
  }
}

export function platformToOs(platform: Platform): DownloadOs {
  if (platform === 'macOS') return 'macos'
  if (platform === 'Linux') return 'linux'
  return 'windows'
}

const formats: DownloadFormat[] = ['exe', 'msi', 'zip', 'appimage', 'deb', 'rpm', 'pkg.tar.zst', 'dmg']

function isAsset(value: unknown): value is DownloadAsset {
  if (!value || typeof value !== 'object') return false
  const item = value as Record<string, unknown>
  return typeof item.name === 'string' && typeof item.size === 'number' && item.size >= 0 &&
    typeof item.format === 'string' && formats.includes(item.format as DownloadFormat) &&
    (item.arch === 'x64' || item.arch === 'arm64' || item.arch === null) &&
    typeof item.downloadUrl === 'string' && item.downloadUrl.startsWith('/api/download/file?') &&
    (item.checksumUrl === null || typeof item.checksumUrl === 'string') &&
    typeof item.upstreamUrl === 'string'
}

function isRelease(value: unknown): value is DownloadRelease {
  if (!value || typeof value !== 'object') return false
  const info = value as Record<string, unknown>
  return (info.os === 'windows' || info.os === 'macos' || info.os === 'linux') &&
    typeof info.version === 'string' && typeof info.name === 'string' &&
    (info.publishedAt === null || typeof info.publishedAt === 'string') &&
    typeof info.releaseUrl === 'string' && info.source === 'github' &&
    typeof info.cachedAt === 'string' && typeof info.expiresAt === 'string' &&
    typeof info.ttlSeconds === 'number' && typeof info.stale === 'boolean' &&
    Array.isArray(info.assets) && info.assets.every(isAsset)
}

export function formatDownloadSize(bytes: number) {
  return `${(bytes / 1_000_000).toFixed(1)} MB`
}

export function formatDownloadFormat(format: DownloadFormat) {
  const labels: Record<DownloadFormat, string> = {
    exe: 'EXE', msi: 'MSI', zip: 'ZIP', appimage: 'AppImage',
    deb: 'DEB', rpm: 'RPM', 'pkg.tar.zst': 'pkg.tar.zst', dmg: 'DMG',
  }
  return labels[format]
}

export async function fetchDownloadInfo(
  os: DownloadOs,
  options: { signal?: AbortSignal } = {},
): Promise<DownloadRelease> {
  let response: Response
  try {
    response = await fetch(`/api/download?os=${encodeURIComponent(os)}`, {
      method: 'POST',
      headers: { Accept: 'application/json' },
      signal: options.signal,
    })
  } catch (error) {
    if (error && typeof error === 'object' && 'name' in error && error.name === 'AbortError') throw error
    throw new DownloadInfoError('network')
  }
  let payload: unknown
  try {
    payload = await response.json()
  } catch {
    throw new DownloadInfoError('response')
  }
  if (!response.ok) {
    const detail = payload && typeof payload === 'object' && 'message' in payload
      ? String(payload.message)
      : undefined
    throw new DownloadInfoError('server', detail)
  }
  if (!isRelease(payload) || payload.os !== os) {
    throw new DownloadInfoError('invalid')
  }
  return payload
}
