/** Public entry points of the JimmCL desktop URI protocol. */
export const protocolLinks = {
  /** Wake an installed instance without changing its current desktop page. */
  wake: 'jimmcl://',
  /** Open (or return to) the launcher's home page. */
  home: 'jimmcl://home',
  /** Open the friends page, or restore a detached network window. */
  friends: 'jimmcl://social/friends',
} as const

const searchableResourcePages = ['browse', 'pack', 'datapack', 'resourcepack', 'shader', 'world', 'plugin'] as const
type SearchableResourcePage = typeof searchableResourcePages[number]

/**
 * Website resource keys mapped to pages from the desktop protocol whitelist.
 * A non-null `searchPage` is the parsed desktop page on which `q` is accepted.
 */
export const resourceProtocolRoutes = {
  game: { path: 'download/install', searchPage: null },
  mod: { path: 'download/mods', searchPage: 'browse' },
  pack: { path: 'download/pack', searchPage: 'pack' },
  texture: { path: 'download/resourcepack', searchPage: 'resourcepack' },
  shader: { path: 'download/shader', searchPage: 'shader' },
  world: { path: 'download/world', searchPage: 'world' },
  data: { path: 'download/datapack', searchPage: 'datapack' },
  plugin: { path: 'download/plugin', searchPage: 'plugin' },
  skin: { path: 'wardrobe/skins', searchPage: null },
} as const satisfies Record<string, { path: string; searchPage: SearchableResourcePage | null }>

export type ResourceProtocolKey = keyof typeof resourceProtocolRoutes

const routePattern = /^[A-Za-z0-9-]+(?:\/[A-Za-z0-9-]+)?\/?$/
const controlCharacters = /[\u0000-\u001F\u007F-\u009F]/
const maxUriLength = 512
const maxQueryLength = 80

function buildJimmclUri(path: string, query?: string) {
  const route = path.endsWith('/') ? path.slice(0, -1) : path
  if (!route || !routePattern.test(path)) throw new TypeError('Invalid JimmCL protocol route')

  let uri = `jimmcl://${route}`
  if (query !== undefined) {
    // Limits apply to the decoded UTF-16 value, before trimming.
    if (!query.trim() || query.length > maxQueryLength || controlCharacters.test(query)) {
      throw new RangeError('Invalid JimmCL protocol search query')
    }
    uri += `?q=${encodeURIComponent(query.trim())}`
  }
  if (uri.length > maxUriLength) throw new RangeError('JimmCL protocol URI is too long')
  return uri
}

/**
 * Build a deep link to a resource page in JimmCL.
 * Pass `query` only for searchable resources; it is sent as `q`, never as a
 * provider, URL or filter. The desktop client still enforces its own parser.
 */
export function resourceProtocolUri(resource: ResourceProtocolKey, query?: string) {
  const target = resourceProtocolRoutes[resource]
  if (!target) throw new TypeError('Unknown JimmCL resource page')
  if (query !== undefined && !target.searchPage) {
    throw new RangeError(`${resource} is not a searchable JimmCL resource page`)
  }
  return buildJimmclUri(target.path, query)
}

/** The URI handler is registered by the Windows desktop build only. */
export function likelySupportsJimmclProtocol() {
  if (typeof navigator === 'undefined') return false
  return /^Win/i.test(navigator.platform) || /Windows NT/i.test(navigator.userAgent)
}
