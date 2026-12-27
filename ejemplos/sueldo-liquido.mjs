// Ejemplo Node 18+ (sin dependencias) para la API REST v1 de Resuelto Ya.
// Uso gratis sin llave (/probar, 5 pruebas válidas/día por IP):
//   node ejemplos/sueldo-liquido.mjs
// Uso producción con llave:
//   RY_LLAVE=ry_TU_LLAVE node ejemplos/sueldo-liquido.mjs

const llave = process.env.RY_LLAVE?.trim() || "";
const url = llave
  ? "https://resueltoya.cl/api/v1/sueldo-liquido"
  : "https://resueltoya.cl/api/v1/sueldo-liquido/probar";

const entrada = {
  bruto: 1200000,
  noImponible: 60000,
  afp: "habitat",
  salud: "fonasa",
  contrato: "indefinido",
  fecha: "2026-12-07",
};

const headers = { "Content-Type": "application/json" };
if (llave) headers.Authorization = `Bearer ${llave}`;

const res = await fetch(url, {
  method: "POST",
  headers,
  body: JSON.stringify(entrada),
});

const data = await res.json();
console.log(`HTTP ${res.status} (${llave ? "producción" : "modo /probar"})`);
if (res.headers.has("X-Creditos-Restantes")) {
  console.log(`Créditos restantes: ${res.headers.get("X-Creditos-Restantes")}`);
}
console.log(JSON.stringify(data, null, 2));
if (!res.ok) process.exit(1);
