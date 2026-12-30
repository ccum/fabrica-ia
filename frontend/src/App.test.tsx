import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "./App";
import type { Movimiento } from "./api";

let guardados: Movimiento[];
let caida: boolean;

beforeEach(() => {
  guardados = [];
  caida = false;
  vi.stubGlobal(
    "fetch",
    vi.fn(async (_ruta: string, opciones?: RequestInit) => {
      if (caida) return new Response("", { status: 500 });
      if (opciones?.method === "POST") {
        const nuevo = {
          id: String(guardados.length + 1),
          ...JSON.parse(String(opciones.body)),
        };
        guardados.push(nuevo);
        return Response.json(nuevo, { status: 201 });
      }
      return Response.json(guardados);
    }),
  );
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("sin movimientos no muestra contador", async () => {
  render(<App />);
  await screen.findByText("Todavía no hay movimientos.");
  expect(screen.queryByText(/\d+ movimientos?/)).toBeNull();
});

test("muestra «1 movimiento» cuando hay uno", async () => {
  guardados = [
    {
      id: "1",
      fecha: "2026-01-10",
      descripcion: "Café ficticio",
      tipo: "gasto",
      moneda: "PEN",
      monto: "12.50",
    },
  ];
  render(<App />);
  await screen.findByText("1 movimiento");
});

test("muestra el plural cuando hay dos o más movimientos", async () => {
  guardados = [
    {
      id: "1",
      fecha: "2026-01-10",
      descripcion: "Café ficticio",
      tipo: "gasto",
      moneda: "PEN",
      monto: "12.50",
    },
    {
      id: "2",
      fecha: "2026-01-11",
      descripcion: "Almuerzo ficticio",
      tipo: "gasto",
      moneda: "PEN",
      monto: "25.00",
    },
  ];
  render(<App />);
  await screen.findByText("2 movimientos");
});

test("actualiza el contador al agregar movimientos sin recargar", async () => {
  const usuario = userEvent.setup();
  render(<App />);
  await screen.findByText("Todavía no hay movimientos.");
  expect(screen.queryByText(/\d+ movimientos?/)).toBeNull();

  const fecha = screen.getByLabelText("Fecha");
  const descripcion = screen.getByLabelText("Descripción");
  const monto = screen.getByLabelText("Monto");

  await usuario.type(fecha, "2026-01-10");
  await usuario.type(descripcion, "Café ficticio");
  await usuario.type(monto, "12.50");
  await usuario.click(screen.getByRole("button", { name: "Agregar" }));

  await screen.findByText("1 movimiento");

  // form.reset() vacía el DOM pero no reinicia la caché interna de user-event.
  await usuario.clear(fecha);
  await usuario.clear(descripcion);
  await usuario.clear(monto);
  await usuario.type(fecha, "2026-01-11");
  await usuario.type(descripcion, "Almuerzo ficticio");
  await usuario.type(monto, "25.00");
  await usuario.click(screen.getByRole("button", { name: "Agregar" }));

  await screen.findByText("2 movimientos");
});

test("agrega un movimiento y lo muestra", async () => {
  render(<App />);
  await screen.findByText("Todavía no hay movimientos.");

  await userEvent.type(screen.getByLabelText("Fecha"), "2026-01-10");
  await userEvent.type(screen.getByLabelText("Descripción"), "Café ficticio");
  await userEvent.type(screen.getByLabelText("Monto"), "12.50");
  await userEvent.click(screen.getByRole("button", { name: "Agregar" }));

  await screen.findByText("Café ficticio");
  screen.getByText("− S/ 12.50");
  expect(guardados[0]).toMatchObject({ monto: "12.50", moneda: "PEN" });
});

test("avisa cuando la API falla", async () => {
  caida = true;
  render(<App />);
  expect((await screen.findByRole("alert")).textContent).toBe(
    "No se pudieron cargar los movimientos.",
  );
});
