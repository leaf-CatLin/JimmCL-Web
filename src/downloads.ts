export type Platform = 'Windows' | 'macOS' | 'Linux'
export type Architecture = 'x64' | 'arm64'

export const releaseTag = 'v2.0.003'
const base = `https://github.com/J1mmyGu0/JimmCL/releases/download/${releaseTag}/`
const product = `JimmCL-${releaseTag}`

function artifact(name: string, bytes: number, format: string, checksum = `${name}.sha256`) {
  return {
    url: base + name,
    checksumUrl: base + checksum,
    size: `${(bytes / 1_000_000).toFixed(1)} MB`,
    format,
  }
}

export const windows = artifact(`${product}.exe`, 16267830, 'EXE', 'SHA256SUMS.txt')
export const macOS = {
  arm64: artifact(`${product}-osx-arm64.zip`, 46786039, 'ZIP'),
  x64: artifact(`${product}-osx-x64.zip`, 49628528, 'ZIP'),
}

function linuxPackage(extension: string, x64: number, arm64: number) {
  const format = extension === 'AppImage' ? extension : extension.toUpperCase()
  return {
    x64: artifact(`${product}-linux-x64.${extension}`, x64, format),
    arm64: artifact(`${product}-linux-arm64.${extension}`, arm64, format),
  }
}

const arch = `jimmcl-${releaseTag.slice(1)}-1`
export const linux = {
  '单文件 · AppImage': linuxPackage('AppImage', 46860792, 44390920),
  'Ubuntu / Debian · DEB': linuxPackage('deb', 51514616, 49076770),
  'Fedora · RPM': linuxPackage('rpm', 52883724, 50189570),
  'Arch Linux · pkg.tar.zst': {
    x64: artifact(`${arch}-x86_64.pkg.tar.zst`, 50275662, 'pkg.tar.zst'),
    arm64: artifact(`${arch}-aarch64.pkg.tar.zst`, 47351490, 'pkg.tar.zst'),
  },
  '便携版 · ZIP': linuxPackage('zip', 51841439, 49348917),
}
