import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { detalleSolicitud, cambiarEstado, estados, descargarAdjunto } from '../api.js'
import { getSesion } from '../auth.js'
import { fechaHora, fechaSolo } from '../utils.js'

export default function DetalleSolicitud() {
  const { id } = useParams()
  const sesion = getSesion()
  const esInterno = sesion.rol === 'interno'
  const volver = esInterno ? '/interno' : '/cliente'

  const [s, setS] = useState(null)
  const [listaEstados, setListaEstados] = useState([])
  const [nuevoEstado, setNuevoEstado] = useState('')
  const [comentario, setComentario] = useState('')
  const [error, setError] = useState('')
  const [aviso, setAviso] = useState('')

  useEffect(() => {
    detalleSolicitud(id)
      .then((d) => { setS(d); setNuevoEstado(d.estado.codigo) })
      .catch((e) => setError(e.message))
    if (esInterno) estados().then(setListaEstados).catch(() => {})
  }, [id])

  async function guardar() {
    setAviso('')
    setError('')
    try {
      const actualizada = await cambiarEstado(id, nuevoEstado, comentario.trim() || undefined)
      setS(actualizada)
      setComentario('')
      setAviso('Estado actualizado')
    } catch (err) {
      setError(err.message) // incluye el 400 (falta comentario) y el 409 (mismo estado)
    }
  }

  async function bajar(a) {
    try {
      await descargarAdjunto(s.id, a.id, a.nombre_original)
    } catch (err) {
      setError(err.message)
    }
  }

  if (!s && error) {
    return <div><p style={{ color: 'red' }}>{error}</p><Link to={volver}>← Volver</Link></div>
  }
  if (!s) return <p>Cargando...</p>

  return (
    <div>
      <h1>Solicitud N° {s.id}: {s.titulo}</h1>
      <p><b>Tipo:</b> {s.tipo_senal.nombre} · <b>Área:</b> {s.area.nombre}</p>
      <p><b>Cliente:</b> {s.cliente.nombre_completo} ({s.cliente.empresa})</p>
      <p><b>Descripción:</b> {s.descripcion}</p>
      <p><b>Cantidad:</b> {s.cantidad}</p>
      <p><b>Medidas:</b> {s.medidas ?? '—'}</p>
      <p><b>Ubicación:</b> {s.ubicacion ?? '—'}</p>
      <p><b>Fecha deseada:</b> {fechaSolo(s.fecha_deseada)}</p>
      <p><b>Observaciones:</b> {s.observaciones ?? '—'}</p>
      <p><b>Creada:</b> {fechaHora(s.creado_en)}</p>
      <p><b>Estado actual:</b> {s.estado.nombre}</p>

      <h2>Adjuntos</h2>
      {s.adjuntos.length === 0 && <p>Sin adjuntos.</p>}
      {s.adjuntos.map((a) => (
        <p key={a.id}>
          {a.nombre_original} <button onClick={() => bajar(a)}>Descargar</button>
        </p>
      ))}

      {esInterno && (
        <>
          <h2>Cambiar estado</h2>
          <select value={nuevoEstado} onChange={(e) => setNuevoEstado(e.target.value)}>
            {listaEstados.map((e) => <option key={e.codigo} value={e.codigo}>{e.nombre}</option>)}
          </select>{' '}
          <input
            placeholder="Comentario (obligatorio si retrocedes)"
            maxLength="500"
            value={comentario}
            onChange={(e) => setComentario(e.target.value)}
          />{' '}
          <button onClick={guardar}>Guardar estado</button>
          {aviso && <span> ✓ {aviso}</span>}
        </>
      )}

      {error && <p style={{ color: 'red' }}>{error}</p>}

      <h2>Historial</h2>
      <ul>
        {s.historial.map((h) => (
          <li key={h.id}>
            {fechaHora(h.cambiado_en)} — {h.estado_anterior ? `${h.estado_anterior.nombre} → ` : ''}
            {h.estado_nuevo.nombre} · {h.usuario.nombre_completo}
            {h.comentario ? ` — "${h.comentario}"` : ''}
          </li>
        ))}
      </ul>
      <Link to={volver}>← Volver</Link>
    </div>
  )
}