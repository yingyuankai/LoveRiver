import type { Reason } from '../content/confession'

type ReasonListProps = Readonly<{ reasons: readonly Reason[] }>

export function ReasonList({ reasons }: ReasonListProps) {
  return (
    <section className="section reveal" aria-labelledby="reasons-title">
      <p className="eyebrow">真实、简单，也不预设以后</p>
      <h2 id="reasons-title">我想说的三件小事</h2>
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
