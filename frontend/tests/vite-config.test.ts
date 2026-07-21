// @vitest-environment node

import { describe, expect, it } from 'vitest'
import config from '../vite.config'

describe('Vite configuration', () => {
  it('uses the LoveRiver GitHub Pages base path', () => {
    expect(typeof config).toBe('object')
    expect((config as { base?: string }).base).toBe('/LoveRiver/')
  })
})
