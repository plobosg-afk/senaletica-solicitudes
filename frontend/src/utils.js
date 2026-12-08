// Fecha con hora (viene en UTC): se muestra en hora local
export const fechaHora = (v) => (v ? new Date(v).toLocaleString('es-CL') : '')

// Fecha sin hora (YYYY-MM-DD): se reordena como DD-MM-YYYY sin usar Date
export const fechaSolo = (v) => (v ? v.split('-').reverse().join('-') : '—')