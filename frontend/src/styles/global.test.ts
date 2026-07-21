/// <reference types="vite/client" />

import { describe, expect, it } from 'vitest'
import css from './global.css?raw'

function channelToLinear(channel: number): number {
  const normalized = channel / 255
  return normalized <= 0.04045
    ? normalized / 12.92
    : ((normalized + 0.055) / 1.055) ** 2.4
}

function luminance(hex: string): number {
  const channels = hex
    .slice(1)
    .match(/.{2}/g)
    ?.map((channel) => channelToLinear(Number.parseInt(channel, 16)))

  if (!channels || channels.length !== 3) {
    throw new Error(`Expected a six-digit hex color, received ${hex}`)
  }

  return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]
}

function contrastRatio(foreground: string, background: string): number {
  const lighter = Math.max(luminance(foreground), luminance(background))
  const darker = Math.min(luminance(foreground), luminance(background))
  return (lighter + 0.05) / (darker + 0.05)
}

describe('global color tokens', () => {
  it.each(['muted', 'rose'])('%s meets WCAG AA contrast on warm white', (token) => {
    const tokenValue = css.match(new RegExp(`--${token}:\\s*(#[0-9a-f]{6})`, 'i'))?.[1]
    const background = css.match(/--warm-white:\s*(#[0-9a-f]{6})/i)?.[1]

    expect(tokenValue).toBeDefined()
    expect(background).toBeDefined()
    expect(contrastRatio(tokenValue!, background!)).toBeGreaterThanOrEqual(4.5)
  })
})
