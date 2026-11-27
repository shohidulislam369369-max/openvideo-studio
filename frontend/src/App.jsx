import { useEffect, useState } from 'react'
import { Clapperboard, Film, Image, Sparkles, Settings2, ArrowUpRight, Play, ShieldCheck } from 'lucide-react'

const API = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export default function App() {
  const [prompt, setPrompt] = useState('')
  const [provider, setProvider] = useState('comfyui')
  const [ratio, setRatio] = useState('16:9')
  const [duration, setDuration] = useState(8)
  const [style, setStyle] = useState('Cinematic documentary')
  const [providers, setProviders] = useState([])
  const [projectId] = useState(() => crypto.randomUUID())
  const [sceneTitle, setSceneTitle] = useState('Opening shot')
  const [scenePrompt, setScenePrompt] = useState('A cinematic close-up of ancient gold coins on a merchant ledger by candlelight.')
  const [scenes, setScenes] = useState([])
  const [job, setJob] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [apiState, setApiState] = useState('Checking API…')

  useEffect(() => {
    fetch(`${API}/api/providers`)
      .then(r => { if (!r.ok) throw new Error('API unavailable'); return r.json() })
      .then(d => { setProviders(d.providers || []); const freeReady=(d.providers||[]).some(p=>p.id==='comfyui'&&p.configured); setApiState(freeReady ? 'API connected · Free GPU ready' : 'API connected · connect ComfyUI GPU'); if (freeReady) setProvider('comfyui') })
      .catch(() => setApiState('API offline — start the backend'))
  }, [])

  useEffect(() => {
    if (!job?.id || ['succeeded','failed','canceled','timeout'].includes(job.status)) return
    const timer = setInterval(async () => {
      try { const r=await fetch(`${API}/api/jobs/${job.id}`); if(r.ok) setJob(await r.json()) } catch {}
    }, 5000)
    return () => clearInterval(timer)
  }, [job?.id, job?.status])

  async function addScene() {
    try { const r=await fetch(`${API}/api/projects/${projectId}/scenes`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:sceneTitle,prompt:scenePrompt,duration_seconds:5,order:scenes.length})}); const d=await r.json(); if(!r.ok) throw new Error(d.detail||'Could not add scene'); setScenes(v=>[...v,d]); } catch(e){setError(e.message)}
  }

  async function submit(e) {
    e.preventDefault()
    setBusy(true); setError(''); setJob(null)
    try {
      const res = await fetch(`${API}/api/jobs`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt, provider, aspect_ratio: ratio, duration_seconds: Number(duration), style })
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Could not submit job')
      setJob(data)
    } catch (err) { setError(err.message) }
    finally { setBusy(false) }
  }

  return <main className="shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-icon"><Clapperboard size={21}/></div><div><b>OpenVideo</b><small>STUDIO</small></div></div>
      <div className="side-label">WORKSPACE</div>
      <div className="nav active"><Film size={17}/> Video Studio</div>
      <div className="nav muted"><Image size={17}/> Image to Video <span>SOON</span></div>
      <div className="nav muted"><Settings2 size={17}/> Providers</div>
      <div className="sidebar-bottom"><ShieldCheck size={16}/><span>Open source foundation<br/><b>FREE OPEN-SOURCE ENGINE</b></span></div>
    </aside>
    <section className="main">
      <header><div><div className="eyebrow">CREATIVE WORKSPACE / VIDEO</div><h1>Make something <em>remarkable.</em></h1><p>Turn an idea into a scene-by-scene video production.</p></div><div className="status"><i/> {apiState}</div></header>
      <div className="content">
        <section className="panel composer">
          <div className="panel-title"><div className="round"><Sparkles size={18}/></div><div><h2>New video project</h2><p>Describe the story you want to bring to life.</p></div></div>
          <form onSubmit={submit}>
            <label>YOUR CREATIVE PROMPT</label>
            <textarea value={prompt} onChange={e=>setPrompt(e.target.value)} required minLength={8} maxLength={4000} placeholder="A cinematic aerial shot over an ancient trading port at sunrise. Merchant ships arrive as traders exchange gold coins in the crowded harbor..." />
            <div className="hint">Tip: describe the subject, action, setting, camera movement and visual mood.</div>
            <div className="fields">
              <div><label>AI ENGINE</label><select value={provider} onChange={e=>setProvider(e.target.value)}>{providers.length ? providers.map(p=><option key={p.id} value={p.id}>{p.name}{p.id==='comfyui'&&!p.configured?' · GPU not connected':''}</option>) : <option value="demo">Demo</option>}</select></div>
              <div><label>ASPECT RATIO</label><select value={ratio} onChange={e=>setRatio(e.target.value)}><option>16:9</option><option>9:16</option><option>1:1</option></select></div>
              <div><label>DURATION</label><select value={duration} onChange={e=>setDuration(e.target.value)}>{[5,8,10,15,30,60,120].map(n=><option key={n} value={n}>{n} seconds</option>)}</select></div>
            </div>
            <label>VISUAL DIRECTION</label><select value={style} onChange={e=>setStyle(e.target.value)}><option>Cinematic documentary</option><option>Photorealistic</option><option>Anime</option><option>Commercial</option><option>Vintage film</option><option>Minimal motion graphics</option></select>
            <button className="create" disabled={busy || prompt.trim().length<8}><Sparkles size={17}/>{busy?'Submitting…':'Create video project'}<ArrowUpRight size={17}/></button>
          </form>
          <div className="storyboard"><div className="story-head"><b>Scene storyboard</b><span>{scenes.length} scenes</span></div><input value={sceneTitle} onChange={e=>setSceneTitle(e.target.value)} placeholder="Scene title"/><textarea className="scene-prompt" value={scenePrompt} onChange={e=>setScenePrompt(e.target.value)} placeholder="Describe this scene..."/><button type="button" className="scene-add" onClick={addScene}>+ Add scene to storyboard</button>{scenes.map((sc,i)=><div className="scene-row" key={sc.id}><b>{String(i+1).padStart(2,'0')} · {sc.title}</b><small>{sc.duration_seconds}s</small><p>{sc.prompt}</p></div>)}</div>
          {error && <div className="error">{error}</div>}
          {job && <div className="result"><b>Project submitted · {job.status}</b><p>{job.message}</p><small>Job ID: {job.id}</small></div>}
        </section>
        <section className="right-col">
          <div className="preview">
            <div className="preview-top"><span>CREATIVE CANVAS</span><span className="live">● WORKSPACE</span></div>
            <div className="preview-art"><div className="orbit o1"/><div className="orbit o2"/><div className="core"><Play size={26} fill="currentColor"/></div><div className="art-caption">YOUR NEXT STORY<br/><b>STARTS HERE</b></div></div>
            <div className="preview-foot"><span>16:9 · LANDSCAPE</span><span>SCENE-BASED WORKFLOW</span></div>
          </div>
          <div className="info-card"><div className="info-icon"><ShieldCheck size={19}/></div><div><b>Your keys. Your control.</b><p>Open-source ComfyUI runs on a GPU runtime you connect. OpenVideo does not send jobs to paid APIs in Free mode.</p></div></div>
          <div className="info-card"><div className="info-icon"><Film size={19}/></div><div><b>Built to grow</b><p>Provider adapters let contributors add generation engines without rewriting the studio.</p></div></div>
        </section>
      </div>
      <footer><span>OPENVIDEO STUDIO <b>v0.2.0</b></span><span>COMMUNITY-DRIVEN · SELF-HOSTABLE · MIT LICENSE</span></footer>
    </section>
  </main>
}
