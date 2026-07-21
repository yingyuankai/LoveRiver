import type { Reason } from '../content/confession'

type ReasonListProps = Readonly<{
  eyebrow: string
  title: string
  reasons: readonly Reason[]
}>

export function ReasonList({ eyebrow, title, reasons }: ReasonListProps) {
  return (
    <section className="section reveal" aria-labelledby="reasons-title">
      <p className="eyebrow">{eyebrow}</p>
      <h2 id="reasons-title">{title}</h2>
      <ol className="reason-list">
        {reasons.map((reason) => (
          <li className="reason" key={reason.key}>
            <div className="reason__label">
              <span>{reason.marker}</span>
              <span>{reason.label}</span>
            </div>
            <div>
              <h3>{reason.title}</h3>
              <p>{reason.body}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  )
}
