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
