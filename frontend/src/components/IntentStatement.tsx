type IntentStatementProps = Readonly<{
  eyebrow: string
  title: string
  body: string
}>

export function IntentStatement({ eyebrow, title, body }: IntentStatementProps) {
  return (
    <section className="section section--center reveal" aria-labelledby="intent-title">
      <p className="eyebrow">{eyebrow}</p>
      <h2 id="intent-title">{title}</h2>
      <p className="body-copy">{body}</p>
    </section>
  )
}
