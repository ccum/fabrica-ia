import { type FormEvent, useCallback, useEffect, useState } from "react";
import {
  crearMovimiento,
  listarMovimientos,
  type Movimiento,
  type MovimientoNuevo,
} from "./api";

const SIMBOLO = { PEN: "S/", USD: "US$" };

export function App() {
  const [movimientos, setMovimientos] = useState<Movimiento[] | null>(null);
  const [error, setError] = useState("");
  const [guardando, setGuardando] = useState(false);

  const cargar = useCallback(async () => {
    try {
      setMovimientos(await listarMovimientos());
      setError("");
    } catch {
      setError("No se pudieron cargar los movimientos.");
    }
  }, []);

  useEffect(() => {
    void cargar();
  }, [cargar]);

  async function guardar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const formulario = evento.currentTarget;
    const datos = Object.fromEntries(new FormData(formulario));
    setGuardando(true);
    try {
      await crearMovimiento(datos as unknown as MovimientoNuevo);
      formulario.reset();
      await cargar();
    } catch {
      setError("No se pudo guardar. Revisa los datos e inténtalo de nuevo.");
    } finally {
      setGuardando(false);
    }
  }

  return (
    <main>
      <h1>Movimientos</h1>
      <form onSubmit={guardar}>
        <label>
          Fecha
          <input name="fecha" type="date" required />
        </label>
        <label>
          Descripción
          <input name="descripcion" maxLength={200} required />
        </label>
        <label>
          Tipo
          <select name="tipo">
            <option value="gasto">Gasto</option>
            <option value="ingreso">Ingreso</option>
          </select>
        </label>
        <label>
          Moneda
          <select name="moneda">
            <option value="PEN">Soles</option>
            <option value="USD">Dólares</option>
          </select>
        </label>
        <label>
          Monto
          <input name="monto" type="number" min="0.01" step="0.01" required />
        </label>
        <button type="submit" disabled={guardando}>
          {guardando ? "Guardando…" : "Agregar"}
        </button>
      </form>

      {error && <p role="alert">{error}</p>}
      {movimientos === null && !error && <p>Cargando…</p>}
      {movimientos?.length === 0 && <p>Todavía no hay movimientos.</p>}
      {movimientos && movimientos.length > 0 && (
        <p>
          {movimientos.length}{" "}
          {movimientos.length === 1 ? "movimiento" : "movimientos"}
        </p>
      )}
      <ul>
        {movimientos?.map((m) => (
          <li key={m.id}>
            <span>
              {m.descripcion}
              <small>{m.fecha}</small>
            </span>
            <strong className={m.tipo}>
              {m.tipo === "gasto" ? "−" : "+"} {SIMBOLO[m.moneda]} {m.monto}
            </strong>
          </li>
        ))}
      </ul>
    </main>
  );
}
