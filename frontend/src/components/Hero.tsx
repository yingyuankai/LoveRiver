type HeroProps = Readonly<{
  recipient: string
  eyebrow: string
  title: string
  opening: string
}>

export function Hero({ recipient, eyebrow, title, opening }: HeroProps) {
  return (
    <header className="hero">
      <div className="hero__orb" aria-hidden="true" />
      <p className="hero__recipient">{recipient}</p>
      <div className="hero__content reveal">
        <p className="eyebrow eyebrow--light">{eyebrow}</p>
        <h1>{title}</h1>
        <span className="hero__rule" aria-hidden="true" />
        <p className="hero__opening">{opening}</p>
        <a className="hero__continue" href="#letter">继续阅读</a>
      </div>
    </header>
  )
}
