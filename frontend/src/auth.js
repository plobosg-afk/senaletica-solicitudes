import { setToken } from './api.js'

export function guardarSesion(respuesta) {
  setToken(respuesta.access_token)
  sessionStorage.setItem('usuario', JSON.stringify(respuesta.usuario))
}

export function getSesion() {
  try {
    return JSON.parse(sessionStorage.getItem('usuario'))
  } catch {
    return null
  }
}

export function cerrarSesion() {
  setToken(null)
  sessionStorage.removeItem('usuario')
}