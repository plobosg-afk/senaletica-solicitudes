import { Routes, Route, Navigate } from 'react-router-dom'
import RutaProtegida from './components/RutaProtegida.jsx'
import Login from './pages/Login.jsx'
import MisSolicitudes from './pages/MisSolicitudes.jsx'
import NuevaSolicitud from './pages/NuevaSolicitud.jsx'
import DetalleSolicitud from './pages/DetalleSolicitud.jsx'
import Bandeja from './pages/Bandeja.jsx'

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />

      {/* Parte del cliente */}
      <Route path="/cliente" element={<RutaProtegida rol="cliente"><MisSolicitudes /></RutaProtegida>} />
      <Route path="/cliente/nueva" element={<RutaProtegida rol="cliente"><NuevaSolicitud /></RutaProtegida>} />
      <Route path="/cliente/solicitud/:id" element={<RutaProtegida rol="cliente"><DetalleSolicitud /></RutaProtegida>} />

      {/* Parte del usuario interno */}
      <Route path="/interno" element={<RutaProtegida rol="interno"><Bandeja /></RutaProtegida>} />
      <Route path="/interno/solicitud/:id" element={<RutaProtegida rol="interno"><DetalleSolicitud /></RutaProtegida>} />

      <Route path="*" element={<Navigate to="/login" />} />
    </Routes>
  )
}