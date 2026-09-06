import { BrowserRouter, Link, Route, Routes } from 'react-router-dom'
import { EmptyState } from './components/states'
import { CatalogPage } from './pages/CatalogPage'
import { CharacterDetailPage } from './pages/CharacterDetailPage'
import styles from './App.module.css'

export default function App() {
  return (
    <BrowserRouter>
      <div className={styles.app}>
        <header className={styles.topbar}>
          <Link to="/" className={styles.brand}>
            Catálogo Avatar
          </Link>
        </header>

        <main className={styles.main}>
          <Routes>
            <Route path="/" element={<CatalogPage />} />
            <Route path="/characters/:id" element={<CharacterDetailPage />} />
            <Route
              path="*"
              element={<EmptyState title="Página no encontrada" hint="El enlace no existe." />}
            />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}
