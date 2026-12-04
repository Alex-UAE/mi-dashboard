/* Envía notificaciones push incluso con la app cerrada.
   Lee tareas/exámenes de Firebase y las suscripciones del navegador. */
const fs = require('fs');
const path = require('path');
const os = require('os');
const webpush = require('web-push');

const FB = 'https://mi-dashboard-uae-default-rtdb.europe-west1.firebasedatabase.app';
const keys = JSON.parse(fs.readFileSync(path.join(os.homedir(), '.local/state/dashboard_push_keys.json'), 'utf8'));
webpush.setVapidDetails('mailto:dashboard@local', keys.publicKey, keys.privateKey);
const SENT_FILE = path.join(os.homedir(), '.local/state/dashboard_push_sent.json');
const EXAMS = [
  {id:'ex1',subject:'Física',date:'2026-12-07',time:'20:00'},
  {id:'ex2',subject:'Cálculo diferencial',date:'2026-12-08',time:'20:00'},
  {id:'ex3',subject:'Computación y sociedad',date:'2026-12-09',time:'18:00'},
  {id:'ex4',subject:'Ofimática 1',date:'2026-12-09',time:'20:00'},
  {id:'ex5',subject:'Introducción al pensamiento crítico',date:'2026-12-10',time:'18:00'},
  {id:'ex6',subject:'Fundamentos de programación',date:'2026-12-10',time:'20:00'},
  {id:'ex7',subject:'Lenguaje y comunicación',date:'2026-12-11',time:'20:00'}
];

async function get(p) {
  const r = await fetch(FB + p + '.json?v=' + Date.now());
  if (!r.ok) return null;
  return r.json();
}
async function del(p) {
  try { await fetch(FB + p + '.json', { method: 'DELETE' }); } catch (e) {}
}
function iso(d) {
  const z = n => String(n).padStart(2, '0');
  return d.getFullYear() + '-' + z(d.getMonth() + 1) + '-' + z(d.getDate());
}
function loadSent() {
  try { return JSON.parse(fs.readFileSync(SENT_FILE, 'utf8')); } catch (e) { return {}; }
}
function saveSent(s) { fs.writeFileSync(SENT_FILE, JSON.stringify(s)); }

async function tick() {
  try {
    const data = await get('/dashboard');
    if (!data || !Array.isArray(data.tasks)) return;
    const subs = (await get('/pushSubscriptions')) || {};
    const list = Object.values(subs).map(x => x && x.sub).filter(Boolean);
    if (!list.length) return;
    const sent = loadSent();
    const today = iso(new Date());
    const msgs = [];

    if (data.notify?.taskReminder !== false) {
      (data.tasks || []).forEach(t => {
        const st = t.status || (t.done ? 'hecha' : 'pendiente');
        if (t.date && t.date <= today && st !== 'hecha' && !sent['task:' + t.id]) {
          msgs.push({ id: 'task:' + t.id, title: 'Recordatorio: ' + t.title,
            body: t.date === today ? 'Tarea para hoy' : 'Tarea vencida', tag: 'task-' + t.id });
        }
      });
    }

    const exams = [...EXAMS, ...(data.examsExtra || [])];
    const days = Number(data.notify?.examDays) || 1;
    exams.forEach(e => {
      const t = new Date(e.date + 'T' + (e.time || '08:00') + ':00').getTime();
      const d = Math.ceil((t - Date.now()) / 86400000);
      if (d >= 0 && d <= days && !sent['exam:' + e.id]) {
        msgs.push({ id: 'exam:' + e.id, title: 'Examen en ' + d + ' día' + (d === 1 ? '' : 's') + ': ' + e.subject,
          body: e.date + ' ' + (e.time || '') + ' · ¡repasa!', tag: 'exam-' + e.id });
      }
    });

    if (!msgs.length) return;
    for (const m of msgs) {
      let ok = false;
      for (const sub of list) {
        try {
          await webpush.sendNotification(sub, JSON.stringify({ title: m.title, body: m.body, tag: m.tag, url: './' }));
          ok = true;
        } catch (err) {
          if (err.statusCode === 410 || err.statusCode === 404) {
            const key = Object.keys(subs).find(k => JSON.stringify(subs[k]?.sub) === JSON.stringify(sub));
            if (key) await del('/pushSubscriptions/' + key);
          }
        }
      }
      if (ok) { sent[m.id] = Date.now(); saveSent(sent); }
    }
  } catch (e) {
    console.error(e.message);
  }
}

(async () => {
  await tick();
  setInterval(tick, 60000);
})();
