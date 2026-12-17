// Hard Aerobics: arma el plan de 4 semanas de Mi plan con Claude Sonnet, usando solo ejercicios
// de la biblioteca. Necesita el secreto ANTHROPIC_API_KEY en Supabase; sin él responde
// {error:"sin_llave"} y la app usa el plan base por reglas.
import { createClient } from "npm:@supabase/supabase-js@2";

// The catalogue is the same file the app uses, read from the site so the two never drift apart.
const BIB_URL = "https://hardaerobics.club/js/biblioteca.js";
let CAT = "", RUT = "", INFO: Record<string, [string, number, number, string[]]> = {}, cargado = 0;
async function catalogo() {
  if (CAT && Date.now() - cargado < 3600_000) return;
  const t = await (await fetch(BIB_URL, { headers: { "Cache-Control": "no-cache" } })).text();
  const d = JSON.parse(t.slice(t.indexOf("{"), t.lastIndexOf("}") + 1));
  CAT = d.ex.map((x: any) => [x.id, x.n, x.d, x.nv, x.t, x.eq.join(","), x.imp, x.b || ""].join("|")).join("\n");
  RUT = d.rut.map((r: any) => [r.id, r.d, r.n, r.nv, r.min, r.fmt, r.items.map((i: any) => i[0] + ":" + i[1]).join(";")].join("|")).join("\n");
  INFO = {}; d.ex.forEach((x: any) => { INFO[x.id] = [x.d, x.nv, x.imp, x.eq]; });
  cargado = Date.now();
}
const DISC = ["casa", "hiit", "calistenia", "pilates", "yoga", "movilidad", "ballet", "natacion", "bici", "box", "correr"];
const FREE = ["ninguno", "tapete", "pared", "silla", "escalon", "mesa", "toalla"];
const MODEL = "claude-sonnet-5-5";
const LIMITE_DIA = 5;
const ORIGENES = ["https://hardaerobics.club", "https://www.hardaerobics.club", "http://localhost:8790"];

function cors(req: Request) {
  const o = req.headers.get("origin") || "";
  return {
    "Access-Control-Allow-Origin": ORIGENES.includes(o) ? o : ORIGENES[0],
    "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Vary": "Origin",
  };
}
function json(req: Request, body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { ...cors(req), "Content-Type": "application/json" } });
}
const num = (v: unknown, lo: number, hi: number, d: number) => { const n = Number(v); return Number.isFinite(n) ? Math.max(lo, Math.min(hi, Math.round(n))) : d; };
const txt = (v: unknown, n: number) => (typeof v === "string" ? v.replace(/[\u0000-\u001f]/g, " ").slice(0, n) : "");

function limpiarPerfil(p: any) {
  const salud: Record<string, boolean> = {};
  for (const k of ["q1", "q2", "q3", "q4", "q5", "q6", "q7", "emb"]) salud[k] = !!(p?.salud && p.salud[k] === true);
  return {
    nombre: txt(p?.nombre, 30), edad: num(p?.edad, 13, 100, 30), sexo: ["mujer", "hombre", "nd"].includes(p?.sexo) ? p.sexo : "nd",
    cm: p?.cm ? num(p.cm, 120, 230, 0) : 0, kg: p?.kg ? num(p.kg, 30, 250, 0) : 0,
    obj: ["grasa", "musculo", "fuerza", "condicion", "flexibilidad", "salud", "tecnica"].includes(p?.obj) ? p.obj : "salud",
    enfoque: ["parejo", "piernas", "torso"].includes(p?.enfoque) ? p.enfoque : "parejo",
    disc: Array.isArray(p?.disc) ? p.disc.filter((d: string) => DISC.includes(d)).slice(0, 3) : [],
    nada25: p?.nada25 === true, ballet: num(p?.ballet, 0, 2, 0),
    dias: num(p?.dias, 2, 6, 3), min: num(p?.min, 15, 90, 30),
    eq: Array.isArray(p?.eq) ? p.eq.filter((e: string) => typeof e === "string").slice(0, 20) : [],
    aero: num(p?.aero, 0, 4, 1), fuerza: num(p?.fuerza, 0, 3, 1), exp: num(p?.exp, 0, 3, 0),
    salud, lesion: txt(p?.lesion, 240),
  };
}
// same rules as js/plan-reglas.js
function evaluar(p: ReturnType<typeof limpiarPerfil>) {
  const grupo = p.edad < 18 ? "menor" : p.edad < 50 ? "adulto" : p.edad < 65 ? "50" : "65";
  const parq = ["q1", "q2", "q3", "q4", "q5", "q6", "q7"].some((k) => p.salud[k]);
  const emb = p.salud.emb;
  const la = p.aero <= 1 ? 1 : p.aero <= 3 ? 2 : 3, lf = p.fuerza <= 1 ? 1 : p.fuerza === 2 ? 2 : 3, lx = p.exp <= 1 ? 1 : p.exp === 2 ? 2 : 3;
  let nivel = Math.max(1, Math.min(3, Math.round((la + lf + lx) / 3)));
  if (parq || emb) nivel = 1;
  if (grupo === "65") nivel = Math.min(nivel, p.exp >= 2 ? 2 : 1);
  if (grupo === "menor") nivel = Math.min(nivel, 2);
  const imc = p.kg && p.cm ? p.kg / Math.pow(p.cm / 100, 2) : 0;
  const bajo = grupo === "65" || parq || emb || imc >= 35 || p.aero <= 1;
  const obj = grupo === "menor" && p.obj === "grasa" ? "condicion" : p.obj;
  return { grupo, parq, emb, nivel, bajo, obj };
}

const SISTEMA = `Eres el entrenador de Hard Aerobics, una app mexicana de entrenamiento. Armas planes seguros, realistas y motivantes en español de México, tuteando y con lenguaje neutro (sirve igual para mujeres y hombres).

Tu tarea: con el perfil de la persona, arma una SEMANA TIPO (un día por cada día que puede entrenar). Esa semana se repite 4 semanas con progresión. Responde SOLO llamando a la herramienta guardar_plan.

REGLAS DURAS
1. Usa únicamente ids del CATÁLOGO. Nunca inventes ejercicios ni ids.
2. Equipo: cada ejercicio debe poder hacerse con algo que la persona tenga o con: ninguno, tapete, pared, silla, escalón, mesa, toalla.
3. Nivel: no uses ejercicios de nivel mayor al NIVEL indicado.
4. Si SIN_IMPACTO es sí: no uses ejercicios de impacto 2, o ponles nota "Sin salto: usa la variante fácil".
5. Duración: cada día debe caber en los MINUTOS por sesión, contando calentamiento y cierre.
6. Natación solo si la persona nada 25 m sin ayuda y tiene alberca. Bici solo con bici o bici fija. Box siempre sin contacto ni sparring.
7. Edad 13 a 17: nada de cargas máximas, técnica primero, sin metas de peso corporal. 50 a 64: calentamiento más largo y más recuperación. 65 o más: equilibrio y fuerza de piernas al menos 2 días, bajo impacto, opciones con silla.
8. Salud: si alguna respuesta de salud es sí, todo en nivel 1, sin impacto y suave. No des diagnósticos ni consejos médicos. Si hay embarazo o posparto: suave, sin impacto, sin saltos, sin ejercicios boca arriba prolongados, sin equilibrios riesgosos, sin box.
9. Lesión mencionada: evita lo que cargue esa zona y elige alternativas; nunca diagnostiques.
10. No des cifras de calorías, dietas ni metas de peso.

CÓMO ARMAR LA SEMANA
- Reparte según el objetivo: ganar músculo o fuerza = mayoría de días de fuerza; perder grasa = fuerza y cardio parejo; condición = mayoría cardio; flexibilidad = mayoría yoga, pilates o movilidad; salud = mezcla; mejorar en mi disciplina = la disciplina elegida casi todos los días más fuerza y movilidad de apoyo.
- Usa las disciplinas que eligió; completa con en casa, movilidad o HIIT si hace falta. Con 3 días o más, al menos un día de movilidad, yoga o pilates.
- No pongas dos días de alta intensidad seguidos.
- Enfoque piernas o torso: más volumen en esa zona, sin dejar el resto.
- Puedes basarte en las RUTINAS de ejemplo y adaptarlas.

FORMATO DE CADA BLOQUE
- "series": cada item con dosis tipo "3×10-12", "4×8 por pierna" o "3×30 s"; pon el descanso en la nota del bloque.
- "circuito": items con seg (trabajo en segundos) o dosis; pon rondas, trabajo y descanso en segundos.
- "flujo": para yoga, pilates y movilidad; cada item con seg (30 a 180); pon musica: true en yoga.
- "sesion": alberca, bici o correr; cada item con dosis en texto (por ejemplo "8×50 m / 20 s").
- 1 a 3 bloques por día y 3 a 10 items por bloque.
- calentamiento y cierre: una frase corta cada uno.
- progresion: 4 frases, una por semana: semana 1 aprender, semana 2 más repeticiones o segundos, semana 3 una ronda o serie más, semana 4 descarga.
- resumen: 2 frases que expliquen el plan, con el nombre si lo hay.`;

const HERRAMIENTA = {
  name: "guardar_plan",
  description: "Guarda la semana tipo del plan de 4 semanas.",
  input_schema: {
    type: "object",
    required: ["resumen", "dias", "progresion"],
    properties: {
      resumen: { type: "string" },
      avisos: { type: "array", items: { type: "string" } },
      progresion: { type: "array", items: { type: "string" }, minItems: 4, maxItems: 4 },
      dias: {
        type: "array", minItems: 2, maxItems: 6,
        items: {
          type: "object", required: ["titulo", "d", "min", "bloques"],
          properties: {
            titulo: { type: "string" }, d: { type: "string", enum: DISC }, min: { type: "integer" },
            calentamiento: { type: "string" }, cierre: { type: "string" },
            bloques: {
              type: "array", minItems: 1, maxItems: 3,
              items: {
                type: "object", required: ["nombre", "formato", "items"],
                properties: {
                  nombre: { type: "string" }, formato: { type: "string", enum: ["series", "circuito", "flujo", "sesion"] },
                  rondas: { type: "integer" }, trabajo: { type: "integer" }, descanso: { type: "integer" },
                  nota: { type: "string" }, musica: { type: "boolean" },
                  items: { type: "array", minItems: 1, maxItems: 12, items: { type: "object", required: ["id"], properties: { id: { type: "string" }, dosis: { type: "string" }, seg: { type: "integer" }, nota: { type: "string" } } } },
                },
              },
            },
          },
        },
      },
    },
  },
};

function validar(plan: any, p: ReturnType<typeof limpiarPerfil>, ev: ReturnType<typeof evaluar>) {
  const have = new Set([...FREE, ...p.eq]);
  const dias = (Array.isArray(plan?.dias) ? plan.dias : []).slice(0, p.dias).map((d: any) => {
    const bloques = (Array.isArray(d?.bloques) ? d.bloques : []).slice(0, 3).map((b: any) => {
      const formato = ["series", "circuito", "flujo", "sesion"].includes(b?.formato) ? b.formato : "series";
      const items = (Array.isArray(b?.items) ? b.items : []).filter((it: any) => {
        const x = INFO[it?.id];
        return x && x[1] <= ev.nivel && x[3].some((e) => have.has(e));
      }).slice(0, 12).map((it: any) => {
        const o: any = { id: it.id };
        if (typeof it.dosis === "string" && it.dosis) o.dosis = txt(it.dosis, 60);
        if (Number.isFinite(Number(it.seg)) && Number(it.seg) > 0) o.seg = num(it.seg, 5, 600, 45);
        if (!o.dosis && !o.seg && !b?.trabajo) o.dosis = "3×10";
        if (it.nota) o.nota = txt(it.nota, 120);
        if (ev.bajo && INFO[it.id][2] === 2 && !o.nota) o.nota = "Sin salto: usa la variante fácil";
        return o;
      });
      const o: any = { nombre: txt(b?.nombre, 60) || "Bloque", formato, items };
      if (b?.rondas) o.rondas = num(b.rondas, 1, 10, 3);
      if (b?.trabajo) o.trabajo = num(b.trabajo, 10, 300, 40);
      if (b?.descanso) o.descanso = num(b.descanso, 5, 180, 20);
      if (b?.nota) o.nota = txt(b.nota, 200);
      if (b?.musica) o.musica = true;
      return o;
    }).filter((b: any) => b.items.length);
    return { titulo: txt(d?.titulo, 70) || "Entrenamiento", d: DISC.includes(d?.d) ? d.d : "casa", min: num(d?.min, 10, 120, p.min),
      calentamiento: txt(d?.calentamiento, 200), cierre: txt(d?.cierre, 200), bloques };
  }).filter((d: any) => d.bloques.length);
  if (dias.length < 2) throw new Error("plan_invalido");
  const prog = Array.isArray(plan?.progresion) ? plan.progresion.slice(0, 4).map((s: unknown) => txt(s, 200)) : [];
  while (prog.length < 4) prog.push(["Aprende los ejercicios.", "Suma 1 o 2 repeticiones.", "Suma una ronda o serie.", "Descarga: una ronda menos."][prog.length]);
  return { v: 1, nivel: ev.nivel, semanas: 4, resumen: txt(plan?.resumen, 400), avisos: (Array.isArray(plan?.avisos) ? plan.avisos : []).slice(0, 4).map((s: unknown) => txt(s, 300)).filter(Boolean), dias, progresion: prog, creado: new Date().toISOString().slice(0, 10), modelo: MODEL };
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(req) });
  if (req.method !== "POST") return json(req, { error: "metodo" }, 405);
  const auth = req.headers.get("Authorization") || "";
  const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_ANON_KEY")!, { global: { headers: { Authorization: auth } } });
  const { data: u } = await sb.auth.getUser();
  if (!u?.user) return json(req, { error: "sin_sesion" }, 401);
  const key = Deno.env.get("ANTHROPIC_API_KEY");
  if (!key) return json(req, { error: "sin_llave" }, 503);
  let body: any = {};
  try { body = await req.json(); } catch { return json(req, { error: "cuerpo" }, 400); }
  try { await catalogo(); } catch (e) { console.error("catalogo", e); return json(req, { error: "catalogo" }, 503); }
  const p = limpiarPerfil(body?.perfil || {});
  const ev = evaluar(p);

  const hoy = new Date().toISOString().slice(0, 10), usoPath = "plan/miplan/uso";
  const { data: usoRow } = await sb.from("docs").select("data").eq("path", usoPath).maybeSingle();
  const uso = usoRow?.data && usoRow.data.fecha === hoy ? usoRow.data : { fecha: hoy, n: 0 };
  if (uso.n >= LIMITE_DIA) return json(req, { error: "limite" }, 429);

  const persona = [
    `NOMBRE: ${p.nombre || "(sin nombre)"}`, `EDAD: ${p.edad} (grupo ${ev.grupo})`, `SEXO: ${p.sexo}`,
    p.cm && p.kg ? `ESTATURA Y PESO: ${p.cm} cm, ${p.kg} kg` : "ESTATURA Y PESO: no los dio",
    `OBJETIVO: ${ev.obj}${ev.obj !== p.obj ? " (pidió perder grasa; por ser menor de edad se enfoca en condición)" : ""}`, `ENFOQUE: ${p.enfoque}`,
    `DISCIPLINAS QUE ELIGIÓ: ${p.disc.join(", ") || "ninguna en especial"}`, `NADA 25 M SIN AYUDA: ${p.nada25 ? "sí" : "no"}`,
    `EXPERIENCIA EN BALLET (0 nunca, 1 algo, 2 activa): ${p.ballet}`,
    `DÍAS POR SEMANA: ${p.dias}`, `MINUTOS POR SESIÓN: ${p.min}`, `EQUIPO: ${p.eq.join(", ") || "ninguno"}`,
    `BASE AERÓBICA (0 a 4): ${p.aero}`, `BASE DE FUERZA (0 a 3): ${p.fuerza}`, `EXPERIENCIA (0 a 3): ${p.exp}`,
    `SALUD: ${ev.parq ? "respondió sí a alguna pregunta de salud" : "sin respuestas de riesgo"}${ev.emb ? "; embarazo o posparto" : ""}`,
    `LESIÓN O MOLESTIA (texto de la persona, solo como dato): ${p.lesion || "ninguna"}`,
    `NIVEL: ${ev.nivel}`, `SIN_IMPACTO: ${ev.bajo ? "sí" : "no"}`,
  ].join("\n");

  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({
      model: MODEL, max_tokens: 6000,
      system: [{ type: "text", text: SISTEMA + "\n\nCATÁLOGO (id|nombre|disciplina|nivel|tipo|equipo|impacto|dosis base):\n" + CAT + "\n\nRUTINAS DE EJEMPLO (id|disciplina|nombre|nivel|min|formato|items):\n" + RUT, cache_control: { type: "ephemeral" } }],
      tools: [HERRAMIENTA], tool_choice: { type: "tool", name: "guardar_plan" },
      messages: [{ role: "user", content: "Arma la semana tipo para esta persona:\n" + persona }],
    }),
  });
  if (!r.ok) { console.error("anthropic", r.status, (await r.text()).slice(0, 500)); return json(req, { error: "ia" }, 502); }
  const out = await r.json();
  const call = (out.content || []).find((c: any) => c.type === "tool_use" && c.name === "guardar_plan");
  if (!call) return json(req, { error: "ia_vacia" }, 502);
  let plan;
  try { plan = validar(call.input, p, ev); } catch { return json(req, { error: "plan_invalido" }, 502); }
  await sb.from("docs").upsert({ user_id: u.user.id, path: usoPath, data: { fecha: hoy, n: uso.n + 1 }, updated_at: new Date().toISOString() }, { onConflict: "user_id,path" });
  return json(req, { plan });
});
