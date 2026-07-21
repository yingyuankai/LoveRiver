import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './App'
import { confession, validateConfession } from './content/confession'
import { applyMetadata } from './lib/applyMetadata'
import './styles/global.css'

const errors = validateConfession(confession)
if (errors.length > 0) {
  throw new Error(`Invalid confession content: ${errors.join('; ')}`)
}

applyMetadata(confession.shell)

const root = document.getElementById('root')
if (!root) {
  throw new Error('Missing #root element')
}

createRoot(root).render(
  <StrictMode>
    <App content={confession} />
  </StrictMode>,
)
