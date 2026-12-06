import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { getTipos, crearSolicitud } from '../api.js'
import { getSesion } from '../auth.js'

const TIPOS_ARCHIVO = ['application/pdf', 'image/png', 'image/jpeg']
const MAX_MB = 2

export default function NuevaSolicitud() {
  const navigate = useNavigate()
  const sesion = getSesion()
  const [tipos, setTipos] = useState([])
  const [tipoId, setTipoId] = useState('')
  const [descripcion, setDescripcion] = useState('')
  const [archivo, setArchivo] = useState(null)
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)

  useEffect(() => {
    getTipos().then(setTipos)
  }, [])

  function elegirArchivo(e) {
    const f = e.target.files[0]
    setError('')
    if (!f) return setArchivo(null)
    if (!TIPOS_ARCHIVO.includes(f.type)) {
      setError('El archivo debe ser PDF, PNG o JPG')
      e.target.value = ''
      return setArchivo(null)
    }
    if (f.size > MAX_MB * 1024 * 1024) {
      setError(`El archivo no puede pesar más de ${MAX_MB} MB`)
      e.target.value = ''
      return setArchivo(null)
    }
    setArchivo(f)
  }

  async function enviar(e) {
    e.preventDefault()
    if (!tipoId) return setError('Selecciona un tipo de señal')
    if (descripcion.trim().length < 10) {
      return setError('La descripción debe tener al menos 10 caracteres')
    }
    setEnviando(true)
    try {
      await crearSolicitud({ clienteId: sesion.id, tipoId, descripcion: descripcion.trim(), archivo })
      navigate('/cliente')
    } catch {
      setError('No se pudo crear la solicitud')
    } finally {
      setEnviando(false)
    }
  }

  return (
    <form onSubmit={enviar}>
      <h1>Nueva solicitud</h1>
      <div>
        <label>Tipo de señal </label>
        <select value={tipoId} onChange={(e) => setTipoId(e.target.value)}>
          <option value="">-- Selecciona --</option>
          {tipos.map((t) => <option key={t.id} value={t.id}>{t.nombre}</option>)}
        </select>
      </div>
      <div>
        <label>Descripción </label><br />
        <textarea rows="4" cols="40" value={descripcion} onChange={(e) => setDescripcion(e.target.value)} />
      </div>
      <div>
        <label>Especificaciones (PDF o imagen, máx. {MAX_MB} MB) </label>
        <input type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={elegirArchivo} />
      </div>
      {error && <p style={{ color: 'red' }}>{error}</p>}
      <button type="submit" disabled={enviando}>{enviando ? 'Enviando...' : 'Enviar solicitud'}</button>
      {' '}<Link to="/cliente">Cancelar</Link>
    </form>
  )
}