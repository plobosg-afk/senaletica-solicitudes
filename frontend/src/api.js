const API = import.meta.env.VITE_API_URL
let token = sessionStorage.getItem('token')

export function setToken(t) {
  token = t
  if (t) sessionStorage.setItem('token', t)
  else sessionStorage.removeItem('token')
}

export class ApiError extends Error {
  constructor(status, message, campos = {}) {
    super(message)
    this.status = status
    this.campos = campos
  }
}

function aError(status, data) {
  if (Array.isArray(data?.detail)) {
    const campos = {}
    for (const e of data.detail) campos[e.loc[e.loc.length - 1]] = e.msg
    return new ApiError(status, 'Revise los campos del formulario', campos)
  }
  return new ApiError(status, data?.detail ?? 'Error inesperado')
}

async function request(path, { method = 'GET', json, form, raw = false } = {}) {
  const headers = {}
  if (token) headers.Authorization = `Bearer ${token}`
  let body
  if (json !== undefined) {
    headers['Content-Type'] = 'application/json'
    body = JSON.stringify(json)
  } else if (form) {
    body = form // FormData: no fijar Content-Type
  }

  let res
  try {
    res = await fetch(`${API}${path}`, { method, headers, body })
  } catch {
    throw new ApiError(0, 'No se pudo conectar con el servidor')
  }

  if (res.status === 401 && path !== '/auth/login') {
    setToken(null)
    sessionStorage.removeItem('usuario')
    window.location.assign('/login')
    throw new ApiError(401, 'Sesión expirada')
  }
  if (!res.ok) throw aError(res.status, await res.json().catch(() => null))
  return raw ? res : res.json()
}

export const login = (email, password) =>
  request('/auth/login', { method: 'POST', json: { email, password } })
export const tiposSenal = () => request('/catalogos/tipos-senal')
export const estados = () => request('/catalogos/estados')
export const crearSolicitud = (datos) =>
  request('/solicitudes', { method: 'POST', json: datos })
export const listarSolicitudes = (q = '') => request(`/solicitudes${q}`)
export const detalleSolicitud = (id) => request(`/solicitudes/${id}`)
export const cambiarEstado = (id, estado, comentario) =>
  request(`/solicitudes/${id}/estado`, { method: 'PATCH', json: { estado, comentario } })

export function subirAdjunto(id, archivo) {
  const form = new FormData()
  form.append('archivo', archivo)
  return request(`/solicitudes/${id}/adjuntos`, { method: 'POST', form })
}

export async function descargarAdjunto(solicitudId, adjuntoId, nombre) {
  const res = await request(
    `/solicitudes/${solicitudId}/adjuntos/${adjuntoId}/descargar`,
    { raw: true }
  )
  const url = URL.createObjectURL(await res.blob())
  const a = Object.assign(document.createElement('a'), { href: url, download: nombre })
  a.click()
  URL.revokeObjectURL(url)
}