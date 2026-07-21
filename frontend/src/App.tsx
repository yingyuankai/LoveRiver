import { Closing } from './components/Closing'
import { Hero } from './components/Hero'
import { IntentStatement } from './components/IntentStatement'
import { Invitation } from './components/Invitation'
import { ReasonList } from './components/ReasonList'
import type { ConfessionContent } from './content/confession'

type AppProps = Readonly<{ content: ConfessionContent }>

export function App({ content }: AppProps) {
  return (
    <div className="site-shell">
      <Hero recipient={content.recipient} {...content.hero} />
      <main id="letter">
        <IntentStatement {...content.intent} />
        <ReasonList {...content.reasonSection} reasons={content.reasons} />
        <Invitation {...content.invitation} />
      </main>
      <Closing {...content.closing} />
    </div>
  )
}
