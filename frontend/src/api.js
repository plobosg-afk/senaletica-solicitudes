// Datos de ejemplo. Más adelante se reemplazan por llamadas reales a la API.
const espera = (ms = 300) => new Promise((r) => setTimeout(r, ms))

const usuarios = [
  { id: 1, usuario: 'cliente1', clave: '1234', rol: 'cliente', nombre: 'Cliente Demo' },
  { id: 2, usuario: 'interno1', clave: '1234', rol: 'interno', nombre: 'Operador Demo' },
]

const tipos = [
  { id: 1, nombre: 'Señal de seguridad' },
  { id: 2, nombre: 'Señal informativa' },
  { id: 3, nombre: 'Señal de tránsito' },
]

let solicitudes = [
  {
    id: 1, clienteId: 1, tipoId: 1,
    descripcion: '10 señales de salida de emergencia para bodega',
    archivo: 'plano-bodega.pdf', estado: 'En revisión', fecha: '2026-12-01',
    historial: [
      { estado: 'Recibido', fecha: '2026-12-01' },
      { estado: 'En revisión', fecha: '2026-12-02' },
    ],
  },
  {
    id: 2, clienteId: 1, tipoId: 2,
    descripcion: 'Letrero de estacionamiento para visitas',
    archivo: null, estado: 'Recibido', fecha: '2026-12-03',
    historial: [{ estado: 'Recibido', fecha: '2026-12-03' }],
  },
]

export const ESTADOS = ['Recibido', 'En revisión', 'Finalizado']

const conTipo = (s) => ({ ...s, tipo: tipos.find((t) => t.id === s.tipoId)?.nombre })

export async function login(usuario, clave) {
  await espera()
  const u = usuarios.find((x) => x.usuario === usuario && x.clave === clave)
  if (!u) throw new Error('Usuario o contraseña incorrectos')
  return { token: 'token-de-ejemplo', id: u.id, rol: u.rol, nombre: u.nombre }
}

export async function getTipos() {
  await espera()
  return tipos
}

export async function getMisSolicitudes(clienteId) {
  await espera()
  return solicitudes.filter((s) => s.clienteId === clienteId).map(conTipo)
}

export async function getTodasLasSolicitudes() {
  await espera()
  return solicitudes.map(conTipo)
}

export async function getSolicitud(id) {
  await espera()
  const s = solicitudes.find((x) => x.id === Number(id))
  if (!s) throw new Error('Solicitud no encontrada')
  return conTipo(s)
}

export async function crearSolicitud({ clienteId, tipoId, descripcion, archivo }) {
  await espera()
  const hoy = new Date().toISOString().slice(0, 10)
  const nueva = {
    id: solicitudes.length + 1, clienteId, tipoId: Number(tipoId), descripcion,
    archivo: archivo ? archivo.name : null, estado: 'Recibido', fecha: hoy,
    historial: [{ estado: 'Recibido', fecha: hoy }],
  }
  solicitudes = [...solicitudes, nueva]
  return conTipo(nueva)
}

export async function cambiarEstado(id, estado) {
  await espera()
  const hoy = new Date().toISOString().slice(0, 10)
  solicitudes = solicitudes.map((s) =>
    s.id === Number(id)
      ? { ...s, estado, historial: [...s.historial, { estado, fecha: hoy }] }
      : s
  )
  return getSolicitud(id)
}