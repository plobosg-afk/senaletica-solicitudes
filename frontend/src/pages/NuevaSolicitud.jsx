import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { tiposSenal, crearSolicitud, subirAdjunto } from '../api.js'

const TIPOS_ARCHIVO = ['application/pdf', 'image/png', 'image/jpeg']
const MAX_MB = 5

const vacio = {
  titulo: '', tipo_senal_id: '', descripcion: '', cantidad: 1,
  medidas: '', ubicacion: '', fecha_deseada: '', observaciones: '',
}

export default function NuevaSolicitud() {
  const navigate = useNavigate()
  const [tipos, setTipos] = useState([])
  const [datos, setDatos] = useState(vacio)
  const [archivo, setArchivo] = useState(null)
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)

  useEffect(() => {
    tiposSenal().then(setTipos).catch((e) => setError(e.message))
  }, [])

  function cambiar(e) {
    setDatos({ ...datos, [e.target.name]: e.target.value })
  }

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

  function validar() {
    const hoy = new Date().toLocaleDateString('en-CA') // YYYY-MM-DD en hora local
    const cant = Number(datos.cantidad)
    if (datos.titulo.trim().length < 3) return 'El título debe tener al menos 3 caracteres'
    if (!datos.tipo_senal_id) return 'Selecciona un tipo de señal'
    if (datos.descripcion.trim().length < 5) return 'La descripción debe tener al menos 5 caracteres'
    if (!Number.isInteger(cant) || cant < 1 || cant > 10000) {
      return 'La cantidad debe ser un número entero entre 1 y 10000'
    }
    if (datos.fecha_deseada && datos.fecha_deseada < hoy) {
      return 'La fecha deseada no puede ser pasada'
    }
    return ''
  }

  async function enviar(e) {
    e.preventDefault()
    const problema = validar()
    if (problema) return setError(problema)
    setError('')

    // Solo se envían los opcionales que tienen valor
    const payload = {
      titulo: datos.titulo.trim(),
      tipo_senal_id: Number(datos.tipo_senal_id),
      descripcion: datos.descripcion.trim(),
      cantidad: Number(datos.cantidad),
    }
    for (const c of ['medidas', 'ubicacion', 'observaciones']) {
      if (datos[c].trim()) payload[c] = datos[c].trim()
    }
    if (datos.fecha_deseada) payload.fecha_deseada = datos.fecha_deseada

    setEnviando(true)
    try {
      const creada = await crearSolicitud(payload)
      if (archivo) {
        try {
          await subirAdjunto(creada.id, archivo)
        } catch (err) {
          alert(`La solicitud N° ${creada.id} se creó, pero el adjunto falló: ${err.message}`)
        }
      }
      navigate('/cliente')
    } catch (err) {
      const campos = Object.keys(err.campos ?? {})
      setError(campos.length ? `${err.message}: ${campos.join(', ')}` : err.message)
    } finally {
      setEnviando(false)
    }
  }

  return (
    <form onSubmit={enviar}>
      <h1>Nueva solicitud</h1>
      <div>
        <label>Título *</label>
        <input name="titulo" maxLength="150" value={datos.titulo} onChange={cambiar} />
      </div>
      <div>
        <label>Tipo de señal *</label>
        <select name="tipo_senal_id" value={datos.tipo_senal_id} onChange={cambiar}>
          <option value="">-- Selecciona --</option>
          {tipos.map((t) => <option key={t.id} value={t.id}>{t.nombre}</option>)}
        </select>
      </div>
      <div>
        <label>Descripción *</label>
        <textarea name="descripcion" rows="4" maxLength="5000" value={datos.descripcion} onChange={cambiar} />
      </div>
      <div>
        <label>Cantidad *</label>
        <input name="cantidad" type="number" min="1" max="10000" value={datos.cantidad} onChange={cambiar} />
      </div>
      <div>
        <label>Medidas</label>
        <input name="medidas" maxLength="150" placeholder="Ej: 30x15 cm" value={datos.medidas} onChange={cambiar} />
      </div>
      <div>
        <label>Ubicación</label>
        <input name="ubicacion" maxLength="255" value={datos.ubicacion} onChange={cambiar} />
      </div>
      <div>
        <label>Fecha deseada</label>
        <input name="fecha_deseada" type="date" value={datos.fecha_deseada} onChange={cambiar} />
      </div>
      <div>
        <label>Observaciones</label>
        <textarea name="observaciones" rows="2" maxLength="2000" value={datos.observaciones} onChange={cambiar} />
      </div>
      <div>
        <label>Especificaciones (PDF, PNG o JPG, máx. {MAX_MB} MB)</label>
        <input type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={elegirArchivo} />
      </div>
      {error && <p style={{ color: 'red' }}>{error}</p>}
      <button type="submit" disabled={enviando}>
        {enviando ? 'Enviando...' : 'Enviar solicitud'}
      </button>{' '}
      <Link to="/cliente">Cancelar</Link>
    </form>
  )
}