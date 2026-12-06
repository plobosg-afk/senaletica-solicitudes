import { Navigate } from 'react-router-dom'
import { getSesion } from '../auth.js'

export default function RutaProtegida({ rol, children }) {
  const sesion = getSesion()
  if (!sesion) return <Navigate to="/login" />
  if (sesion.rol !== rol) {
    return <Navigate to={sesion.rol === 'interno' ? '/interno' : '/cliente'} />
  }
  return children
}