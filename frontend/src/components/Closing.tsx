type ClosingProps = Readonly<{
  responseHint: string
  signature: string
}>

export function Closing({ responseHint, signature }: ClosingProps) {
  return (
    <footer className="closing reveal">
      <p>{responseHint}</p>
      <p className="closing__signature">—— {signature}</p>
    </footer>
  )
}
