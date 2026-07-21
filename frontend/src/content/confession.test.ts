import { describe, expect, it } from 'vitest'
import {
  confession,
  type ConfessionDraft,
  validateConfession,
} from './confession'

describe('confession content', () => {
  it('ships with complete copy and exactly three reasons', () => {
    expect(validateConfession(confession)).toEqual([])
    expect(confession.reasons).toHaveLength(3)
  })

  it('keeps the reason section copy in the content configuration', () => {
    expect(confession.reasonSection).toEqual({
      eyebrow: '真实、简单，也不预设以后',
      title: '我想说的三件小事',
    })
  })

  it('keeps document shell and navigation copy in the content configuration', () => {
    expect(Object.keys(confession.shell)).toEqual(['title', 'description', 'noscript'])
    expect(confession.shell.title).toBe(confession.hero.title)
    expect(confession.shell.noscript.trim()).not.toHaveLength(0)
    expect(confession.hero.continueLabel.trim()).not.toHaveLength(0)
  })

  it('reports empty document shell and navigation fields', () => {
    const invalid = {
      ...confession,
      shell: { title: ' ', description: ' ', noscript: ' ' },
      hero: { ...confession.hero, continueLabel: ' ' },
    } satisfies ConfessionDraft

    expect(validateConfession(invalid)).toEqual([
      'shell.title must not be empty',
      'shell.description must not be empty',
      'shell.noscript must not be empty',
      'hero.continueLabel must not be empty',
    ])
  })

  it('reports empty fields and the wrong reason count', () => {
    const invalid: ConfessionDraft = {
      ...confession,
      recipient: '   ',
      reasons: confession.reasons.slice(0, 2),
    }

    expect(validateConfession(invalid)).toEqual([
      'recipient must not be empty',
      'reasons must contain exactly 3 items',
    ])
  })
})
