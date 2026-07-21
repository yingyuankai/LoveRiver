import { render, screen, within } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { App } from './App'
import { confession } from './content/confession'

describe('App', () => {
  it('renders the complete confession in semantic order', () => {
    render(<App content={confession} />)
    expect(screen.getByRole('heading', { level: 1, name: confession.hero.title })).toBeVisible()
    expect(screen.getByText(confession.recipient)).toBeVisible()

    const main = screen.getByRole('main')
    for (const reason of confession.reasons) {
      expect(within(main).getByRole('heading', { name: reason.title })).toBeVisible()
      expect(within(main).getByText(reason.body)).toBeVisible()
    }

    expect(screen.getByRole('contentinfo')).toHaveTextContent(confession.closing.responseHint)
    expect(screen.getByRole('contentinfo')).toHaveTextContent(confession.closing.signature)
  })

  it('is read-only and only offers an in-page continue link', () => {
    render(<App content={confession} />)
    expect(document.querySelector('form')).not.toBeInTheDocument()
    expect(screen.queryByRole('button')).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: '继续阅读' })).toHaveAttribute('href', '#letter')
  })

  it('renders reason section headings from its content configuration', () => {
    const content = {
      ...confession,
      reasonSection: {
        eyebrow: '用配置替换的理由眉题',
        title: '用配置替换的理由标题',
      },
    }

    render(<App content={content} />)

    expect(screen.getByText(content.reasonSection.eyebrow)).toBeVisible()
    expect(screen.getByRole('heading', { name: content.reasonSection.title })).toBeVisible()
  })
})
