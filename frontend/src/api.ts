export type MovimientoNuevo = {
  fecha: string;
  descripcion: string;
  tipo: "ingreso" | "gasto";
  moneda: "PEN" | "USD";
  // Texto, no number: así el monto no pierde precisión.
  monto: string;
};

export type Movimiento = MovimientoNuevo & { id: string };

async function pedir<T>(ruta: string, opciones?: RequestInit): Promise<T> {
  const respuesta = await fetch(ruta, opciones);
  if (!respuesta.ok) {
    throw new Error(`La API respondió ${respuesta.status}`);
  }
  return (await respuesta.json()) as T;
}

export const listarMovimientos = () => pedir<Movimiento[]>("/api/movimientos");

export const crearMovimiento = (nuevo: MovimientoNuevo) =>
  pedir<Movimiento>("/api/movimientos", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(nuevo),
  });
