type InvitationProps = Readonly<{
  eyebrow: string
  title: string
  body: string
}>

export function Invitation({ eyebrow, title, body }: InvitationProps) {
  return (
    <section className="section section--invitation reveal" aria-labelledby="invitation-title">
      <p className="eyebrow">{eyebrow}</p>
      <h2 id="invitation-title">{title}</h2>
      <p className="body-copy">{body}</p>
    </section>
  )
}
