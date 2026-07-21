import { describe, expect, it } from 'vitest'
import { applyMetadata } from './applyMetadata'

describe('applyMetadata', () => {
  it('updates the title and description', () => {
    document.head.innerHTML = '<meta name="description" content="old" />'
    applyMetadata({ title: '新标题', description: '新描述' })
    expect(document.title).toBe('新标题')
    expect(document.querySelector('meta[name="description"]')).toHaveAttribute(
      'content',
      '新描述',
    )
  })
})
