import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { getMisSolicitudes } from '../api.js'
import { getSesion, cerrarSesion } from '../auth.js'

export default function MisSolicitudes() {
  const navigate = useNavigate()
  const sesion = getSesion()
  const [lista, setLista] = useState([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    getMisSolicitudes(sesion.id)
      .then(setLista)
      .catch(() => setError('No se pudieron cargar las solicitudes'))
      .finally(() => setCargando(false))
  }, [])

  function salir() {
    cerrarSesion()
    navigate('/login')
  }

  return (
    <div>
      <h1>Mis solicitudes</h1>
      <p>Hola, {sesion.nombre} · <button onClick={salir}>Cerrar sesión</button></p>
      <Link to="/cliente/nueva">+ Nueva solicitud</Link>

      {cargando && <p>Cargando...</p>}
      {error && <p style={{ color: 'red' }}>{error}</p>}
      {!cargando && !error && lista.length === 0 && <p>Aún no tienes solicitudes.</p>}

      {lista.length > 0 && (
        <table border="1" cellPadding="6">
          <thead>
            <tr><th>N°</th><th>Tipo</th><th>Fecha</th><th>Estado</th><th></th></tr>
          </thead>
          <tbody>
            {lista.map((s) => (
              <tr key={s.id}>
                <td>{s.id}</td>
                <td>{s.tipo}</td>
                <td>{s.fecha}</td>
                <td>{s.estado}</td>
                <td><Link to={`/cliente/solicitud/${s.id}`}>Ver</Link></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}