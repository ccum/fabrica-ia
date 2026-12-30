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
        const nuevo = { id: "1", ...JSON.parse(String(opciones.body)) };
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
