import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'
import { confession } from './src/content/confession'
import { confessionShellHtml } from './src/lib/confessionShellHtml'

export default defineConfig({
  base: '/LoveRiver/',
  plugins: [react(), confessionShellHtml(confession.shell)],
  test: {
    environment: 'jsdom',
    setupFiles: './tests/setup.ts',
    css: true,
  },
})
