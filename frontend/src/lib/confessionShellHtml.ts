import type { Plugin } from 'vite'
import type { ConfessionContent } from '../content/confession'

const titlePlaceholder = '<!-- confession-shell:title -->'
const descriptionPlaceholder =
  '<meta name="description" content="" /><!-- confession-shell:description -->'
const noscriptPlaceholder = '<!-- confession-shell:noscript -->'

function escapeHtml(value: string): string {
  return value.replace(
    /[&<>"']/g,
    (character) =>
      ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;',
      })[character]!,
  )
}

function replacePlaceholder(html: string, placeholder: string, value: string): string {
  if (!html.includes(placeholder)) {
    throw new Error(`Missing confession shell placeholder: ${placeholder}`)
  }
  return html.replace(placeholder, value)
}

export function confessionShellHtml(shell: ConfessionContent['shell']): Plugin {
  return {
    name: 'confession-shell-html',
    transformIndexHtml(html) {
      const withTitle = replacePlaceholder(html, titlePlaceholder, escapeHtml(shell.title))
      const withDescription = replacePlaceholder(
        withTitle,
        descriptionPlaceholder,
        `<meta name="description" content="${escapeHtml(shell.description)}" />`,
      )
      return replacePlaceholder(withDescription, noscriptPlaceholder, escapeHtml(shell.noscript))
    },
  }
}
