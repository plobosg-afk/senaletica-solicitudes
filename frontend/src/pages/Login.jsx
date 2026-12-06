import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { login } from '../api.js'
import { guardarSesion } from '../auth.js'

export default function Login() {
  const navigate = useNavigate()
  const [usuario, setUsuario] = useState('')
  const [clave, setClave] = useState('')
  const [error, setError] = useState('')
  const [cargando, setCargando] = useState(false)

  async function enviar(e) {
    e.preventDefault() // evita que la página se recargue
    setError('')
    if (!usuario.trim() || !clave) {
      setError('Ingresa usuario y contraseña')
      return
    }
    setCargando(true)
    try {
      const sesion = await login(usuario.trim(), clave)
      guardarSesion(sesion)
      navigate(sesion.rol === 'interno' ? '/interno' : '/cliente')
    } catch (err) {
      setError(err.message)
    } finally {
      setCargando(false)
    }
  }

  return (
    <form onSubmit={enviar}>
      <h1>Iniciar sesión</h1>
      <div>
        <label>Usuario </label>
        <input value={usuario} onChange={(e) => setUsuario(e.target.value)} />
      </div>
      <div>
        <label>Contraseña </label>
        <input type="password" value={clave} onChange={(e) => setClave(e.target.value)} />
      </div>
      {error && <p style={{ color: 'red' }}>{error}</p>}
      <button type="submit" disabled={cargando}>
        {cargando ? 'Entrando...' : 'Entrar'}
      </button>
      <p>Prueba: cliente1 / 1234 o interno1 / 1234</p>
    </form>
  )
}