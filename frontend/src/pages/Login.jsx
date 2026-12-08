import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { login } from '../api.js'
import { guardarSesion } from '../auth.js'

export default function Login() {
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [cargando, setCargando] = useState(false)

  async function enviar(e) {
    e.preventDefault()
    setError('')
    if (!email.trim() || !password) {
      setError('Ingresa correo y contraseña')
      return
    }
    setCargando(true)
    try {
      const respuesta = await login(email.trim(), password)
      guardarSesion(respuesta)
      navigate(respuesta.usuario.rol === 'interno' ? '/interno' : '/cliente')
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
        <label>Correo</label>
        <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
      </div>
      <div>
        <label>Contraseña</label>
        <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
      </div>
      {error && <p style={{ color: 'red' }}>{error}</p>}
      <button type="submit" disabled={cargando}>
        {cargando ? 'Entrando...' : 'Entrar'}
      </button>
      <p>Prueba: cliente1@example.com o interno.seguridad@example.com (clave Demo2026!)</p>
    </form>
  )
}