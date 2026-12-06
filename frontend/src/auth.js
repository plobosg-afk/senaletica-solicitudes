export function guardarSesion(sesion) {
  localStorage.setItem('sesion', JSON.stringify(sesion))
}

export function getSesion() {
  try {
    return JSON.parse(localStorage.getItem('sesion'))
  } catch {
    return null
  }
}

export function cerrarSesion() {
  localStorage.removeItem('sesion')
}