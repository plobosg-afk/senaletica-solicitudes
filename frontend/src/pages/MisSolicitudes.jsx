import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { listarSolicitudes } from '../api.js'
import { getSesion, cerrarSesion } from '../auth.js'
import { fechaHora } from '../utils.js'

export default function MisSolicitudes() {
  const navigate = useNavigate()
  const sesion = getSesion()
  const [lista, setLista] = useState([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    listarSolicitudes()
      .then((r) => setLista(r.items))
      .catch((e) => setError(e.message))
      .finally(() => setCargando(false))
  }, [])

  function salir() {
    cerrarSesion()
    navigate('/login')
  }

  return (
    <div>
      <h1>Mis solicitudes</h1>
      <p>Hola, {sesion.nombre_completo} · <button onClick={salir}>Cerrar sesión</button></p>
      <Link to="/cliente/nueva">+ Nueva solicitud</Link>

      {cargando && <p>Cargando...</p>}
      {error && <p style={{ color: 'red' }}>{error}</p>}
      {!cargando && !error && lista.length === 0 && <p>Aún no tienes solicitudes.</p>}

      {lista.length > 0 && (
        <table>
          <thead>
            <tr><th>N°</th><th>Título</th><th>Tipo</th><th>Creada</th><th>Estado</th><th></th></tr>
          </thead>
          <tbody>
            {lista.map((s) => (
              <tr key={s.id}>
                <td>{s.id}</td>
                <td>{s.titulo}</td>
                <td>{s.tipo_senal.nombre}</td>
                <td>{fechaHora(s.creado_en)}</td>
                <td>{s.estado.nombre}</td>
                <td><Link to={`/cliente/solicitud/${s.id}`}>Ver</Link></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}