// @vitest-environment node

import { describe, expect, it } from 'vitest'
import config from '../vite.config'
import { confession } from '../src/content/confession'

describe('Vite configuration', () => {
  it('uses the LoveRiver GitHub Pages base path', () => {
    expect(typeof config).toBe('object')
    expect((config as { base?: string }).base).toBe('/LoveRiver/')
  })

  it('injects escaped shell copy through the Vite HTML transform', async () => {
    const plugins = (config as { plugins?: unknown[] }).plugins ?? []
    const plugin = plugins.find(
      (candidate): candidate is {
        name: string
        transformIndexHtml: (html: string) => string | Promise<string>
      } =>
        typeof candidate === 'object' &&
        candidate !== null &&
        'name' in candidate &&
        candidate.name === 'confession-shell-html',
    )

    expect(plugin).toBeDefined()
    if (!plugin) return

    const shell = (confession as unknown as {
      shell: { title: string; description: string; noscript: string }
    }).shell
    const original = { ...shell }
    Object.assign(shell, {
      title: '<告白 & "你">',
      description: "愿意 <靠近> & '坦诚'",
      noscript: '请勿 <script>alert("x")</script>',
    })

    try {
      const transformed = await plugin.transformIndexHtml(`
        <meta name="description" content="" /><!-- confession-shell:description -->
        <title><!-- confession-shell:title --></title>
        <noscript><!-- confession-shell:noscript --></noscript>
      `)

      expect(transformed).toContain('<title>&lt;告白 &amp; &quot;你&quot;&gt;</title>')
      expect(transformed).toContain(
        '<meta name="description" content="愿意 &lt;靠近&gt; &amp; &#39;坦诚&#39;" />',
      )
      expect(transformed).toContain(
        '<noscript>请勿 &lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;</noscript>',
      )
      expect(transformed).not.toContain('confession-shell:')
      expect(transformed).not.toContain('<script>alert')
    } finally {
      Object.assign(shell, original)
    }
  })
})
