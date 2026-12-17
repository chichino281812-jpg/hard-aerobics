// Hard Aerobics: coach en vivo.
// modo "km": Claude escribe una frase con los datos del kilómetro y ElevenLabs la dice con la voz de Cristina.
// modo "serie": Claude escribe el reporte de una serie analizada por el coach de técnica.
// Secretos: ANTHROPIC_API_KEY (los dos modos) y ELEVENLABS_API_KEY (modo km). Sin ellos responde
// sin_llave o sin_voz y la app usa sus frases grabadas.
import { createClient } from "npm:@supabase/supabase-js@2";

const VOZ = "CaJslL1xziwefCeTNzHv"; // Cristina Campos
const ORIGENES = ["https://hardaerobics.club", "https://www.hardaerobics.club", "http://localhost:8790"];
const LIMITE = { km: 80, serie: 25 };

function cors(req: Request) {
  const o = req.headers.get("origin") || "";
  return { "Access-Control-Allow-Origin": ORIGENES.includes(o) ? o : ORIGENES[0], "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS", "Vary": "Origin" };
}
function json(req: Request, body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { ...cors(req), "Content-Type": "application/json" } });
}
function b64(buf: ArrayBuffer) {
  const u = new Uint8Array(buf); let s = "";
  for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode(...u.subarray(i, i + 0x8000));
  return btoa(s);
}

const SIS_KM = `Eres Cristina, la coach de carrera de Hard Aerobics, una app mexicana. Hablas al oído de quien corre, justo después de que la app dijo el número de kilómetro y su ritmo.

Escribe UNA sola frase, de 6 a 18 palabras, en español de México, tuteando, con energía de coach real.
- Reacciona a los datos de este momento: compara con el kilómetro anterior, con su última carrera o con su ritmo fácil típico, o dile cuánto falta. Escoge lo más útil ahora.
- No repitas el número de kilómetro ni el ritmo exacto: ya se dijeron.
- En trote fácil, si va muy rápido, pídele que suelte. En la prueba de 5 km, empújalo.
- No inventes datos que no estén. Nada de emojis, comillas ni etiquetas. Varía: no uses las ideas de la lista "dicho".
- Los ritmos vienen en segundos por kilómetro (360 = 6:00 por km). Si mencionas tiempos, dilos como se hablan ("seis minutos").`;

const SIS_SERIE = `Eres el coach de técnica de Hard Aerobics, una app mexicana. Recibes el análisis de una serie hecho con visión por computadora (33 puntos del cuerpo): calificación por repetición, velocidad de subida, pérdida de velocidad y fallas detectadas.

Escribe un reporte corto en español de México, tuteando, en 3 párrafos breves y sin títulos:
1. Lo que salió bien, con un dato concreto.
2. Lo más importante a corregir, con una o dos indicaciones físicas concretas (qué sentir o hacer), no genéricas.
3. Qué hacer en la siguiente serie: según la pérdida de velocidad, si subir peso, mantener o cortar antes.
Máximo 130 palabras. No inventes datos. Si algo se ve raro (por ejemplo, una velocidad imposible), dilo y sugiere grabar de lado con todo el cuerpo a la vista. No des consejos médicos.`;

async function claude(key: string, model: string, system: string, user: string, max: number) {
  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({ model, max_tokens: max, system, messages: [{ role: "user", content: user }] }),
  });
  if (!r.ok) { console.error("anthropic", r.status, (await r.text()).slice(0, 300)); throw new Error("ia"); }
  const out = await r.json();
  return (out.content || []).filter((c: any) => c.type === "text").map((c: any) => c.text).join("").trim();
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(req) });
  if (req.method !== "POST") return json(req, { error: "metodo" }, 405);
  const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_ANON_KEY")!, { global: { headers: { Authorization: req.headers.get("Authorization") || "" } } });
  const { data: u } = await sb.auth.getUser();
  if (!u?.user) return json(req, { error: "sin_sesion" }, 401);
  let body: any = {};
  try { body = await req.json(); } catch { return json(req, { error: "cuerpo" }, 400); }
  const modo = body?.modo === "serie" ? "serie" : "km";
  const key = Deno.env.get("ANTHROPIC_API_KEY");
  if (!key) return json(req, { error: "sin_llave" }, 503);
  const xi = Deno.env.get("ELEVENLABS_API_KEY");
  if (modo === "km" && !xi) return json(req, { error: "sin_voz" }, 503);
  const datos = JSON.stringify(body?.datos ?? {}).slice(0, 5000);

  const hoy = new Date().toISOString().slice(0, 10), usoPath = "plan/coach/uso";
  const { data: row } = await sb.from("docs").select("data").eq("path", usoPath).maybeSingle();
  const uso = row?.data && row.data.fecha === hoy ? row.data : { fecha: hoy, km: 0, serie: 0 };
  if ((uso[modo] || 0) >= LIMITE[modo]) return json(req, { error: "limite" }, 429);
  uso[modo] = (uso[modo] || 0) + 1;
  await sb.from("docs").upsert({ user_id: u.user.id, path: usoPath, data: uso, updated_at: new Date().toISOString() }, { onConflict: "user_id,path" });

  try {
    if (modo === "serie") {
      const texto = await claude(key, "claude-sonnet-5-5", SIS_SERIE, "Datos de la serie:\n" + datos, 600);
      return json(req, { texto });
    }
    let texto = await claude(key, "claude-haiku-5-5", SIS_KM, "Datos de este momento:\n" + datos, 120);
    texto = texto.replace(/["“”«»*_#]/g, "").split("\n")[0].slice(0, 160);
    const tts = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${VOZ}?output_format=mp3_44100_64`, {
      method: "POST",
      headers: { "xi-api-key": xi!, "content-type": "application/json", "accept": "audio/mpeg" },
      body: JSON.stringify({ text: texto, model_id: "eleven_flash_v2_5", language_code: "es", voice_settings: { stability: 0.45, similarity_boost: 0.8, style: 0.35, use_speaker_boost: true } }),
    });
    if (!tts.ok) { console.error("elevenlabs", tts.status, (await tts.text()).slice(0, 300)); return json(req, { error: "voz", texto }, 502); }
    return json(req, { texto, audio: b64(await tts.arrayBuffer()) });
  } catch (e) {
    console.error(e);
    return json(req, { error: "ia" }, 502);
  }
});
