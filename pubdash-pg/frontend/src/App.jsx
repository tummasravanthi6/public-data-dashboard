import { useState, useEffect } from 'react'

const API = 'https://public-data-dashboard.onrender.com/api'

const INDUSTRIES = [
  { id:'crypto',      label:'₿ Crypto',       color:'#f7931a' },
  { id:'finance',     label:'💹 Finance',      color:'#00dca0' },
  { id:'economy',     label:'📈 Economy',      color:'#2f8fff' },
  { id:'energy',      label:'⚡ Energy',       color:'#ffaa00' },
  { id:'climate',     label:'🌍 Climate',      color:'#4ade80' },
  { id:'healthcare',  label:'🏥 Healthcare',   color:'#f472b6' },
  { id:'agriculture', label:'🌾 Agriculture',  color:'#a3e635' },
  { id:'tech',        label:'🤖 Tech & AI',    color:'#a855f7' },
]

const css = `
  *, *::before, *::after { box-sizing:border-box; margin:0; padding:0 }
  html, body, #root { min-height:100%; background:#07090f; color:#c9ddf5; font-family:'Outfit',sans-serif }
  * { scrollbar-width:thin; scrollbar-color:rgba(255,255,255,.1) transparent }
  *::-webkit-scrollbar { width:4px }
  *::-webkit-scrollbar-thumb { background:rgba(255,255,255,.12); border-radius:4px }
  @keyframes spin { to{transform:rotate(360deg)} }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.4} }
`
document.head.appendChild(Object.assign(document.createElement('style'),{textContent:css}))
document.head.appendChild(Object.assign(document.createElement('link'),{rel:'stylesheet',href:'https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&family=JetBrains+Mono:wght@400;700&display=swap'}))

function useData(endpoint) {
  const [data,    setData]    = useState(null)
  const [loading, setLoading] = useState(true)
  const [error,   setError]   = useState(null)
  const load = async () => {
    setLoading(true); setError(null)
    try {
      const r = await fetch(`${API}/${endpoint}`)
      if(!r.ok) throw new Error(`HTTP ${r.status}`)
      setData(await r.json())
    } catch(e) { setError(e.message) }
    finally { setLoading(false) }
  }
  useEffect(() => { load() }, [endpoint])
  return { data, loading, error, reload: load }
}

function Spinner() {
  return <div style={{width:28,height:28,borderRadius:'50%',border:'2px solid rgba(255,255,255,.1)',borderTop:'2px solid #00dca0',animation:'spin 1s linear infinite',margin:'20px auto'}}/>
}

function Card({label, value, sub, color='#00dca0', up}) {
  const sign = up === true ? '▲' : up === false ? '▼' : ''
  const col  = up === true ? '#4ade80' : up === false ? '#f87171' : '#c9ddf5'
  return (
    <div style={{background:'rgba(255,255,255,.03)',border:'1px solid rgba(255,255,255,.07)',borderRadius:14,padding:'14px 16px'}}>
      <div style={{fontSize:'.65rem',color:'#435570',textTransform:'uppercase',letterSpacing:'.05em',marginBottom:6}}>{label}</div>
      <div style={{fontSize:'1.2rem',fontWeight:700,color,fontFamily:'monospace'}}>{value}</div>
      {sub && <div style={{fontSize:'.68rem',color:col,marginTop:4}}>{sign} {sub}</div>}
    </div>
  )
}

function SimpleBar({items, color}) {
  if(!items||!items.length) return null
  const max = Math.max(...items.map(i=>i.value),1)
  return (
    <div style={{display:'flex',flexDirection:'column',gap:7}}>
      {items.map((item,i) => (
        <div key={i} style={{display:'flex',alignItems:'center',gap:10}}>
          <div style={{fontSize:'.68rem',color:'#c9ddf5',width:130,flexShrink:0,overflow:'hidden',textOverflow:'ellipsis',whiteSpace:'nowrap'}}>{item.label}</div>
          <div style={{flex:1,background:'rgba(255,255,255,.05)',borderRadius:4,height:16,overflow:'hidden'}}>
            <div style={{height:'100%',width:`${(item.value/max)*100}%`,background:`linear-gradient(90deg,${color},${color}88)`,borderRadius:4,display:'flex',alignItems:'center',justifyContent:'flex-end',paddingRight:4,minWidth:30,transition:'width .8s ease'}}>
              <span style={{fontSize:'.58rem',color:'#07090f',fontWeight:700,fontFamily:'monospace'}}>{item.value>1e9?`$${(item.value/1e9).toFixed(0)}B`:item.value>1e6?`$${(item.value/1e6).toFixed(0)}M`:item.value>1000?item.value.toLocaleString():item.value}</span>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}

// ── Industry panels ───────────────────────────────────────────────────────────
function CryptoPanel() {
  const {data,loading,error} = useData('crypto')
  if(loading) return <Spinner/>
  if(error)   return <div style={{color:'#f87171',fontSize:'.8rem'}}>⚠️ {error}</div>
  return (
    <div style={{display:'flex',flexDirection:'column',gap:16}}>
      <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fill,minmax(160px,1fr))',gap:10}}>
        {(data||[]).slice(0,6).map(c => (
          <Card key={c.symbol} label={c.symbol} color='#f7931a'
            value={`$${Number(c.price_usd).toLocaleString(undefined,{maximumFractionDigits:2})}`}
            sub={`${c.change_24h?.toFixed(2)}% 24h`}
            up={c.change_24h > 0 ? true : c.change_24h < 0 ? false : undefined}
          />
        ))}
      </div>
      <div>
        <div style={{fontSize:'.65rem',color:'#435570',marginBottom:8,textTransform:'uppercase',letterSpacing:'.05em'}}>Market Cap</div>
        <SimpleBar color='#f7931a' items={(data||[]).slice(0,8).map(c=>({label:c.name, value:c.market_cap}))}/>
      </div>
    </div>
  )
}

function FinancePanel() {
  const {data,loading,error} = useData('finance')
  if(loading) return <Spinner/>
  if(error)   return <div style={{color:'#f87171',fontSize:'.8rem'}}>⚠️ {error}</div>
  return (
    <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fill,minmax(170px,1fr))',gap:10}}>
      {(data||[]).map(f => (
        <Card key={f.symbol} label={f.name} color='#00dca0'
          value={f.price > 1000 ? f.price.toLocaleString(undefined,{maximumFractionDigits:0}) : f.price?.toFixed(2)}
          sub={`${f.change_pct?.toFixed(2)}%`}
          up={f.change_pct > 0 ? true : f.change_pct < 0 ? false : undefined}
        />
      ))}
    </div>
  )
}

function EconomyPanel() {
  const {data,loading,error} = useData('economy')
  if(loading) return <Spinner/>
  if(error)   return <div style={{color:'#f87171',fontSize:'.8rem'}}>⚠️ {error}</div>
  const grouped = {}
  ;(data||[]).forEach(r => {
    if(!grouped[r.indicator]) grouped[r.indicator] = []
    grouped[r.indicator].push(r)
  })
  return (
    <div style={{display:'flex',flexDirection:'column',gap:16}}>
      {Object.entries(grouped).map(([indicator, rows]) => (
        <div key={indicator}>
          <div style={{fontSize:'.65rem',color:'#435570',marginBottom:8,textTransform:'uppercase',letterSpacing:'.05em'}}>{indicator}</div>
          <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fill,minmax(150px,1fr))',gap:8}}>
            {rows.map(r => (
              <Card key={r.country+r.indicator} label={r.country} color='#2f8fff'
                value={r.value > 1e12 ? `$${(r.value/1e12).toFixed(1)}T` : r.value > 1e9 ? `$${(r.value/1e9).toFixed(0)}B` : `${r.value?.toFixed(1)}%`}
                sub={`Year: ${r.year}`}
              />
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}

function EnergyPanel() {
  const {data,loading,error} = useData('energy')
  if(loading) return <Spinner/>
  if(error)   return <div style={{color:'#f87171',fontSize:'.8rem'}}>⚠️ {error}</div>
  return (
    <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fill,minmax(170px,1fr))',gap:10}}>
      {(data||[]).map(e => (
        <Card key={e.commodity} label={e.commodity} color='#ffaa00'
          value={`$${e.price?.toFixed(2)}`} sub={e.unit}
        />
      ))}
    </div>
  )
}

function ClimatePanel() {
  const {data,loading,error} = useData('climate')
  if(loading) return <Spinner/>
  if(error)   return <div style={{color:'#f87171',fontSize:'.8rem'}}>⚠️ {error}</div>
  const cities = [...new Set((data||[]).map(r=>r.location))]
  return (
    <div style={{display:'flex',flexDirection:'column',gap:14}}>
      {cities.map(city => {
        const rows = (data||[]).filter(r=>r.location===city)
        return (
          <div key={city}>
            <div style={{fontSize:'.72rem',fontWeight:600,color:'#ecf4ff',marginBottom:6}}>📍 {city}</div>
            <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fill,minmax(130px,1fr))',gap:8}}>
              {rows.map(r => (
                <Card key={r.metric} label={r.metric} color='#4ade80'
                  value={`${r.value} ${r.unit}`}
                />
              ))}
            </div>
          </div>
        )
      })}
    </div>
  )
}

function HealthcarePanel() {
  const {data,loading,error} = useData('healthcare')
  if(loading) return <Spinner/>
  if(error)   return <div style={{color:'#f87171',fontSize:'.8rem'}}>⚠️ {error}</div>
  const grouped = {}
  ;(data||[]).forEach(r => {
    if(!grouped[r.indicator]) grouped[r.indicator] = []
    grouped[r.indicator].push(r)
  })
  return (
    <div style={{display:'flex',flexDirection:'column',gap:16}}>
      {Object.entries(grouped).map(([indicator, rows]) => (
        <div key={indicator}>
          <div style={{fontSize:'.65rem',color:'#435570',marginBottom:8,textTransform:'uppercase',letterSpacing:'.05em'}}>{indicator}</div>
          <SimpleBar color='#f472b6' items={rows.map(r=>({label:r.country, value:parseFloat(r.value?.toFixed(1))}))}/>
        </div>
      ))}
    </div>
  )
}

function AgriculturePanel() {
  const {data,loading,error} = useData('agriculture')
  if(loading) return <Spinner/>
  if(error)   return <div style={{color:'#f87171',fontSize:'.8rem'}}>⚠️ {error}</div>
  return (
    <div style={{display:'flex',flexDirection:'column',gap:14}}>
      <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fill,minmax(150px,1fr))',gap:10}}>
        {(data||[]).map(a => (
          <Card key={a.commodity} label={a.commodity} color='#a3e635'
            value={a.price_index?.toFixed(1)} sub={`Index · ${a.month}`}
          />
        ))}
      </div>
      <SimpleBar color='#a3e635' items={(data||[]).map(a=>({label:a.commodity, value:parseFloat(a.price_index?.toFixed(1))}))}/>
    </div>
  )
}

function TechPanel() {
  const {data,loading,error} = useData('tech')
  if(loading) return <Spinner/>
  if(error)   return <div style={{color:'#f87171',fontSize:'.8rem'}}>⚠️ {error}</div>
  const models   = (data||[]).filter(d=>d.metric==='HF Model Count')
  const datasets = (data||[]).filter(d=>d.metric==='HF Dataset Count')
  return (
    <div style={{display:'flex',flexDirection:'column',gap:14}}>
      {datasets.length > 0 && (
        <Card label="HuggingFace Total Datasets" color='#a855f7'
          value={datasets[0]?.value?.toLocaleString()}
        />
      )}
      <div style={{fontSize:'.65rem',color:'#435570',textTransform:'uppercase',letterSpacing:'.05em',marginBottom:4}}>Models by Task</div>
      <SimpleBar color='#a855f7' items={models.map(d=>({label:d.label, value:d.value}))}/>
    </div>
  )
}

const PANELS = {
  crypto:      CryptoPanel,
  finance:     FinancePanel,
  economy:     EconomyPanel,
  energy:      EnergyPanel,
  climate:     ClimatePanel,
  healthcare:  HealthcarePanel,
  agriculture: AgriculturePanel,
  tech:        TechPanel,
}

// ── App ───────────────────────────────────────────────────────────────────────
export default function App() {
  const [active,   setActive]   = useState('crypto')
  const [lastSync, setLastSync] = useState(null)
  const industry = INDUSTRIES.find(i=>i.id===active)
  const PanelComp = PANELS[active]

  useEffect(() => {
    fetch(`${API}/last-updated`)
      .then(r=>r.json())
      .then(d => {
        const ok = d.find(x=>x.status==='OK')
        if(ok) setLastSync(new Date(ok.fetched_at).toLocaleString())
      }).catch(()=>{})
  }, [active])

  return (
    <div style={{minHeight:'100vh',display:'flex',flexDirection:'column'}}>
      {/* Header */}
      <div style={{padding:'16px 24px',borderBottom:'1px solid rgba(255,255,255,.07)',background:'rgba(0,0,0,.3)',display:'flex',alignItems:'center',gap:12,flexShrink:0}}>
        <div style={{width:36,height:36,borderRadius:10,background:'linear-gradient(135deg,#00dca0,#2f8fff)',display:'flex',alignItems:'center',justifyContent:'center',fontWeight:700,fontSize:11,color:'#07090f',fontFamily:'monospace',flexShrink:0}}>PD</div>
        <div style={{flex:1}}>
          <div style={{fontSize:'1rem',fontWeight:700,color:'#ecf4ff'}}>Public Data Dashboard</div>
          <div style={{fontSize:'.65rem',color:'#435570',display:'flex',alignItems:'center',gap:6,marginTop:1}}>
            <span style={{width:5,height:5,borderRadius:'50%',background:'#00dca0',display:'inline-block',animation:'pulse 2s infinite'}}/>
            {lastSync ? `Last updated: ${lastSync}` : 'Connecting…'}
            · 8 industries · SQL Server
          </div>
        </div>
        <div style={{fontSize:'.6rem',padding:'4px 10px',borderRadius:20,background:'rgba(0,220,160,.1)',border:'1px solid rgba(0,220,160,.25)',color:'#00dca0'}}>🔒 Local</div>
      </div>

      <div style={{display:'flex',flex:1,minHeight:0}}>
        {/* Sidebar */}
        <div style={{width:160,borderRight:'1px solid rgba(255,255,255,.07)',padding:'12px 8px',display:'flex',flexDirection:'column',gap:4,flexShrink:0,background:'rgba(0,0,0,.2)'}}>
          {INDUSTRIES.map(ind => (
            <button key={ind.id} onClick={()=>setActive(ind.id)}
              style={{padding:'9px 12px',borderRadius:10,border:`1px solid ${active===ind.id?ind.color+'50':'transparent'}`,background:active===ind.id?`${ind.color}12`:'transparent',color:active===ind.id?ind.color:'#435570',cursor:'pointer',fontSize:'.72rem',fontWeight:active===ind.id?600:400,textAlign:'left',transition:'all .15s'}}>
              {ind.label}
            </button>
          ))}
        </div>

        {/* Main content */}
        <div style={{flex:1,padding:20,overflowY:'auto'}}>
          <div style={{marginBottom:16,display:'flex',alignItems:'center',gap:10}}>
            <div style={{width:4,height:20,borderRadius:2,background:industry?.color}}/>
            <div style={{fontSize:'1rem',fontWeight:700,color:'#ecf4ff'}}>{industry?.label}</div>
          </div>
          <PanelComp/>
        </div>
      </div>
    </div>
  )
}
