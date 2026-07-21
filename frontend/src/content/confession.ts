export type ReasonKey = 'appreciation' | 'honesty' | 'respect'

export type Reason = Readonly<{
  key: ReasonKey
  marker: '01' | '02' | '03'
  label: string
  title: string
  body: string
}>

export type ConfessionContent = Readonly<{
  shell: Readonly<{ title: string; description: string; noscript: string }>
  recipient: string
  hero: Readonly<{ eyebrow: string; title: string; opening: string; continueLabel: string }>
  intent: Readonly<{ eyebrow: string; title: string; body: string }>
  reasonSection: Readonly<{ eyebrow: string; title: string }>
  reasons: readonly [Reason, Reason, Reason]
  invitation: Readonly<{ eyebrow: string; title: string; body: string }>
  closing: Readonly<{ responseHint: string; signature: string }>
}>

export type ConfessionDraft = Omit<ConfessionContent, 'reasons'> & {
  readonly reasons: readonly Reason[]
}

export function validateConfession(content: ConfessionDraft): string[] {
  const fields: ReadonlyArray<readonly [string, string]> = [
    ['shell.title', content.shell.title],
    ['shell.description', content.shell.description],
    ['shell.noscript', content.shell.noscript],
    ['recipient', content.recipient],
    ['hero.eyebrow', content.hero.eyebrow],
    ['hero.title', content.hero.title],
    ['hero.opening', content.hero.opening],
    ['hero.continueLabel', content.hero.continueLabel],
    ['intent.eyebrow', content.intent.eyebrow],
    ['intent.title', content.intent.title],
    ['intent.body', content.intent.body],
    ['reasonSection.eyebrow', content.reasonSection.eyebrow],
    ['reasonSection.title', content.reasonSection.title],
    ['invitation.eyebrow', content.invitation.eyebrow],
    ['invitation.title', content.invitation.title],
    ['invitation.body', content.invitation.body],
    ['closing.responseHint', content.closing.responseHint],
    ['closing.signature', content.closing.signature],
  ]

  const errors = fields
    .filter(([, value]) => value.trim().length === 0)
    .map(([name]) => `${name} must not be empty`)

  if (content.reasons.length !== 3) {
    errors.push('reasons must contain exactly 3 items')
  }

  content.reasons.forEach((reason, index) => {
    for (const [name, value] of [
      ['label', reason.label],
      ['title', reason.title],
      ['body', reason.body],
    ] as const) {
      if (value.trim().length === 0) {
        errors.push(`reasons[${index}].${name} must not be empty`)
      }
    }
  })

  return errors
}

export const confession = {
  shell: {
    title: '想把喜欢，安静地说给你听',
    description: '一封真诚、克制，也不催促答案的信。',
    noscript: '请启用 JavaScript 阅读这封信；页面不会收集或发送你的任何信息。',
  },
  recipient: '给你',
  hero: {
    eyebrow: '第一次，我想认真说出喜欢',
    title: '想把喜欢，安静地说给你听',
    opening: '不预设我们的以后，也不催促一个答案。只是想诚实地告诉你：我想更认真地认识你。',
    continueLabel: '继续阅读',
  },
  intent: {
    eyebrow: '关于这份喜欢',
    title: '我想认真地靠近一点',
    body: '这不是一份要求你立即回应的期待。它只是一次清楚、坦诚的表达，也把选择和节奏完整地留给你。',
  },
  reasonSection: {
    eyebrow: '真实、简单，也不预设以后',
    title: '我想说的三件小事',
  },
  reasons: [
    {
      key: 'appreciation',
      marker: '01',
      label: '欣赏',
      title: '我喜欢与你相处时的感觉',
      body: '和你说话时，我会感到放松，也会自然地想多了解你一点。这份欣赏来自真实的相处，而不是想象出来的故事。',
    },
    {
      key: 'honesty',
      marker: '02',
      label: '坦诚',
      title: '我想认真地认识你更多',
      body: '我不想用遥远的承诺包装此刻，只想把自己的心意说清楚：如果你愿意，我希望我们能多一些了解彼此的机会。',
    },
    {
      key: 'respect',
      marker: '03',
      label: '尊重',
      title: '你的感受，比答案更重要',
      body: '你不需要马上回答，也不用因为这封信承担压力。无论你的选择是什么，我都会认真尊重。',
    },
  ],
  invitation: {
    eyebrow: '如果你也愿意',
    title: '找一个轻松的时间见面吧',
    body: '我们可以一起喝杯咖啡，或者安静地散散步。只是多认识彼此一点，不需要预先定义什么。',
  },
  closing: {
    responseHint: '不用现在回答。等你觉得合适时，可以在微信上告诉我，或者下次见面时再说。',
    signature: '一个想认真认识你的人',
  },
} as const satisfies ConfessionContent
