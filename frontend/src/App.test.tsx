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
    const intentHeading = within(main).getByRole('heading', { name: confession.intent.title })
    const intentBody = within(main).getByText(confession.intent.body)
    expect(intentHeading).toBeVisible()
    expect(intentBody).toBeVisible()

    const firstReasonHeading = within(main).getByRole('heading', {
      name: confession.reasons[0].title,
    })
    for (const reason of confession.reasons) {
      expect(within(main).getByRole('heading', { name: reason.title })).toBeVisible()
      expect(within(main).getByText(reason.body)).toBeVisible()
    }

    const invitationHeading = within(main).getByRole('heading', {
      name: confession.invitation.title,
    })
    const invitationBody = within(main).getByText(confession.invitation.body)
    expect(invitationHeading).toBeVisible()
    expect(invitationBody).toBeVisible()

    const closing = screen.getByRole('contentinfo')
    const closingResponse = within(closing).getByText(confession.closing.responseHint)
    expect(closingResponse).toBeVisible()
    expect(closing).toHaveTextContent(confession.closing.signature)

    expect(intentHeading.compareDocumentPosition(firstReasonHeading)).toBe(
      Node.DOCUMENT_POSITION_FOLLOWING,
    )
    expect(intentBody.compareDocumentPosition(firstReasonHeading)).toBe(
      Node.DOCUMENT_POSITION_FOLLOWING,
    )
    const lastReasonBody = within(main).getByText(confession.reasons[2].body)
    expect(lastReasonBody.compareDocumentPosition(invitationHeading)).toBe(
      Node.DOCUMENT_POSITION_FOLLOWING,
    )
    expect(invitationBody.compareDocumentPosition(closingResponse)).toBe(
      Node.DOCUMENT_POSITION_FOLLOWING,
    )
  })

  it('is read-only and only offers an in-page continue link', () => {
    render(<App content={confession} />)
    expect(document.querySelector('form')).not.toBeInTheDocument()
    expect(screen.queryByRole('button')).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: confession.hero.continueLabel })).toHaveAttribute(
      'href',
      '#letter',
    )
  })

  it('renders the continue link label from the content configuration', () => {
    const content = {
      ...confession,
      hero: { ...confession.hero, continueLabel: '从配置继续' },
    }

    render(<App content={content} />)

    expect(screen.getByRole('link', { name: content.hero.continueLabel })).toHaveAttribute(
      'href',
      '#letter',
    )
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
