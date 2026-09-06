import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './styles/tokens.css' // ÚNICA fuente de color / espaciado / radio — global
import './index.css'
import App from './App.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
