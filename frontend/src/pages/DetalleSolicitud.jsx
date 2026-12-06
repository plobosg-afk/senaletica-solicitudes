import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { getSolicitud, cambiarEstado, ESTADOS } from '../api.js'
import { getSesion } from '../auth.js'

export default function DetalleSolicitud() {
  const { id } = useParams()
  const sesion = getSesion()
  const esInterno = sesion.rol === 'interno'
  const volver = esInterno ? '/interno' : '/cliente'

  const [s, setS] = useState(null)
  const [nuevoEstado, setNuevoEstado] = useState('')
  const [error, setError] = useState('')
  const [mensaje, setMensaje] = useState('')

  useEffect(() => {
    getSolicitud(id)
      .then((datos) => { setS(datos); setNuevoEstado(datos.estado) })
      .catch((e) => setError(e.message))
  }, [id])

  async function guardar() {
    setMensaje('')
    try {
      const actualizada = await cambiarEstado(id, nuevoEstado)
      setS(actualizada)
      setMensaje('Estado actualizado')
    } catch {
      setError('No se pudo cambiar el estado')
    }
  }

  if (error) return <div><p style={{ color: 'red' }}>{error}</p><Link to={volver}>← Volver</Link></div>
  if (!s) return <p>Cargando...</p>

  return (
    <div>
      <h1>Solicitud N° {s.id}</h1>
      <p><b>Tipo:</b> {s.tipo}</p>
      <p><b>Descripción:</b> {s.descripcion}</p>
      <p><b>Adjunto:</b> {s.archivo ?? 'Sin adjunto'}</p>
      <p><b>Fecha:</b> {s.fecha}</p>
      <p><b>Estado actual:</b> {s.estado}</p>

      {esInterno && (
        <div>
          <select value={nuevoEstado} onChange={(e) => setNuevoEstado(e.target.value)}>
            {ESTADOS.map((e) => <option key={e}>{e}</option>)}
          </select>{' '}
          <button onClick={guardar}>Guardar estado</button>
          {mensaje && <span> ✓ {mensaje}</span>}
        </div>
      )}

      <h2>Historial</h2>
      <ul>
        {s.historial.map((h, i) => <li key={i}>{h.fecha} — {h.estado}</li>)}
      </ul>
      <Link to={volver}>← Volver</Link>
    </div>
  )
}