import React, { useState, useEffect, useMemo } from 'react';
import { createRoot } from 'react-dom/client';
import { Activity, BarChart3, ChartNoAxesCombined, CircleHelp, ClipboardList, ExternalLink, Eye, Heart, House, Link2, Menu, Play, Settings, ShieldCheck, Star, Search, TrendingUp, Users, X as CloseIcon } from 'lucide-react';
import { PLATFORMS } from './platforms';
import '../styles.css';

const initial = { links: [], simulations: [] };
async function desktop(action, payload = {}) {
  if (!window.argusReady) throw new Error('Start ARGUS Social using RUN.bat or the desktop EXE.');
  const bridge = await Promise.race([window.argusReady, new Promise((_, reject) => setTimeout(() => reject(new Error('Desktop backend connection timed out.')), 8000))]);
  const result = await new Promise(resolve => bridge.dispatch(action, JSON.stringify(payload), resolve));
  const parsed = JSON.parse(result);
  if (parsed.error) throw new Error(parsed.error);
  return parsed;
}
const format = n => Number(n).toLocaleString('en-GB');
function IconMetric({ icon: Icon, label, value, subtitle }) { return <article className="metric"><div className="metric-title"><span>{label}</span><Icon size={19}/></div><strong>{value}</strong><small>{subtitle}</small></article>; }
function App() {
  const [section, setSection] = useState('Dashboard');
  const [platform, setPlatform] = useState('All');
  const [search, setSearch] = useState('');
  const [kind, setKind] = useState('All');
  const [favorites, setFavorites] = useState(false);
  const [editing, setEditing] = useState(null);
  const [store, setStore] = useState(initial);
  const [linkInput, setLinkInput] = useState('');
  const [message, setMessage] = useState('');
  const [targets, setTargets] = useState({ views: '1000', likes: '100', followers: '25' });
  const [menu, setMenu] = useState(false);
  async function request(action, payload) {
    try { const result = await desktop(action, payload); setStore(result.state); if (result.message) setMessage(result.message); return true; }
    catch (error) { setMessage(error.message); return false; }
  }
  useEffect(() => { request('state'); }, []);
  const filtered = useMemo(() => store.links.filter(l => {
    if (platform !== 'All' && l.platform !== platform) return false;
    if (section !== 'Links') return true;
    const terms = search.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const text = [l.url,l.platform,l.kind,l.notes,l.tags].join(' ').toLowerCase();
    return (kind === 'All' || l.kind === kind) && (!favorites || Boolean(l.favorite)) && terms.every(term => text.includes(term));
  }).sort((a,b)=>Number(Boolean(b.favorite))-Number(Boolean(a.favorite))), [store.links, platform, section, search, kind, favorites]);
  async function saveDetails(event) {
    event.preventDefault();
    if (await request('edit', editing)) setEditing(null);
  }
  const totals = useMemo(() => store.simulations.reduce((a, s) => ({ views: a.views + s.views, likes: a.likes + s.likes, followers: a.followers + s.followers }), { views: 0, likes: 0, followers: 0 }), [store.simulations]);
  async function addLink(e) { e.preventDefault(); if (await request('add', {url: linkInput})) setLinkInput(''); }
  async function runSimulation(e) { e.preventDefault(); await request('simulate', Object.fromEntries(Object.entries(targets).map(([k,v]) => [k, Number(v)]))); }
  const nav = [['Dashboard',House],['Links',Link2],['Simulator',Play],['Analytics',BarChart3],['Activity',ClipboardList],['Settings',Settings]];
  const latest = store.simulations[0];
  return <div className="shell">
    <aside className={menu ? 'sidebar open' : 'sidebar'}>
      <div className="brand"><div className="brand-mark">A<span>·</span></div><div><b>ARGUS <em>SOCIAL</em></b><small>INTELLIGENCE THROUGH OBSERVATION</small></div></div>
      <p className="nav-label">WORKSPACE</p><nav>{nav.map(([name,Icon]) => <button key={name} className={section === name ? 'nav-item selected' : 'nav-item'} onClick={() => {setSection(name);setMenu(false);setEditing(null);}}><Icon size={18}/>{name}</button>)}</nav>
      <div className="sidebar-bottom"><ShieldCheck size={17}/> Safe simulation mode <span className="dot"/></div>
    </aside>
    {menu && <button className="overlay" aria-label="Close menu" onClick={() => setMenu(false)} />}
    <main className="main"><header className="top"><div className="top-left"><button className="mobile-menu" aria-label="Open menu" onClick={() => setMenu(true)}><Menu size={22}/></button><div className="crumb">Workspace <span>/</span> <b>{section}</b></div></div><div className="top-right"><span className="live-dot"/> LOCAL WORKSPACE <div className="avatar">AS</div></div></header>
    <div className="content"><div className="heading"><div><div className="eyebrow">ARGUS INTELLIGENCE / SOCIAL PLATFORM</div><h1>{section}</h1><p>{section === 'Dashboard' ? 'Your social intelligence command centre.' : section === 'Simulator' ? 'Model engagement growth using synthetic data. No external requests are sent.' : section === 'Links' ? 'Organise public profile and video links in one place.' : section === 'Analytics' ? 'Visualise your locally simulated engagement activity.' : section === 'Activity' ? 'Review your saved link and simulation history.' : 'Workspace settings and integration information.'}</p></div><span className="version">v0.3.0 · DESKTOP</span></div>
    {message && <div className="notice" role="status"><CircleHelp size={17}/><span>{message}</span><button onClick={() => setMessage('')} aria-label="Dismiss"><CloseIcon size={17}/></button></div>}
    {(section === 'Dashboard' || section === 'Analytics') && <>
      <div className="metric-grid"><IconMetric icon={Link2} label="Tracked links" value={format(store.links.length)} subtitle="Saved on this device"/><IconMetric icon={Eye} label="Simulated views" value={format(totals.views)} subtitle="Synthetic only"/><IconMetric icon={Heart} label="Simulated likes" value={format(totals.likes)} subtitle="Synthetic only"/><IconMetric icon={Users} label="Simulated followers" value={format(totals.followers)} subtitle="Synthetic only"/></div>
      <div className="two-col"><section className="panel"><div className="panel-heading"><div><h2><ChartNoAxesCombined size={19}/> Engagement overview</h2><p>Latest simulation · cumulative sample</p></div></div><Graph series={latest?.series}/></section><section className="panel"><div className="panel-heading"><div><h2><Activity size={19}/> Platform coverage</h2><p>Four supported social platforms</p></div></div><div className="platform-list">{PLATFORMS.map(p => <div className="platform-line" key={p}><span className={'platform-logo '+p.toLowerCase()}>{p === 'YouTube' ? '▶' : p === 'Instagram' ? '◎' : p === 'TikTok' ? '♪' : '𝕏'}</span><span>{p}</span><small>{store.links.filter(l=>l.platform===p).length} links</small><button className="pill platform-browse" onClick={()=>{setPlatform(p);setKind('All');setSearch('');setFavorites(false);setEditing(null);setSection('Links');}} aria-label={'Browse '+p+' links'}>Browse</button></div>)}</div><div className="hint"><ShieldCheck size={17}/> Live analytics will require official platform permissions where available.</div></section></div>
    </>}
    {(section === 'Dashboard' || section === 'Links') && <section className="panel">
      <div className="panel-heading"><div><h2><Link2 size={19}/> Link intelligence</h2><p>Add a public video or profile URL</p></div>{section === 'Links' && <button className="secondary" onClick={()=>request('import')}>Import links</button>}</div>
      <form className="link-form" onSubmit={addLink}><input aria-label="Social media URL" type="url" required value={linkInput} onChange={e=>setLinkInput(e.target.value)} placeholder="https://www.tiktok.com/@profile/video/..." /><button className="primary" type="submit">Add link</button></form>
      {section === 'Links' && <>
        <div className="library-controls"><label className="search-field"><Search size={16}/><input aria-label="Search links" placeholder="Search URLs, notes or tags" value={search} onChange={e=>setSearch(e.target.value)}/></label>
          <select aria-label="Filter link type" value={kind} onChange={e=>setKind(e.target.value)}><option value="All">All types</option><option value="profile">Profiles</option><option value="video">Videos / posts</option></select>
          <button className={'secondary favorite-filter '+(favorites?'active':'')} aria-pressed={favorites} onClick={()=>setFavorites(v=>!v)}><Star size={15}/> Favourites</button>
        </div>
        {editing && <form className="link-editor" onSubmit={saveDetails}><h3>Edit link details</h3><p className="editor-url">{store.links.find(l=>l.id===editing.id)?.url}</p><label>Notes<textarea aria-label="Link notes" rows="3" maxLength={1000} value={editing.notes} onChange={e=>setEditing(old=>({...old,notes:e.target.value}))}/></label><label>Tags (comma-separated)<input aria-label="Link tags" maxLength={250} value={editing.tags} onChange={e=>setEditing(old=>({...old,tags:e.target.value}))}/></label><div className="editor-actions"><label className="check-row"><input type="checkbox" checked={editing.favorite} onChange={e=>setEditing(old=>({...old,favorite:e.target.checked}))}/> Favourite</label><button type="button" className="secondary" onClick={()=>setEditing(null)}>Cancel</button><button className="primary" type="submit">Save details</button></div></form>}
      </>}
      <div className="filter-bar"><span>Saved links · {filtered.length}</span><select aria-label="Filter platform" value={platform} onChange={e=>setPlatform(e.target.value)}>{['All',...PLATFORMS].map(p=><option key={p}>{p}</option>)}</select></div>
      {filtered.length ? <div className="saved-links">{filtered.map(item=><div className="saved-link" key={item.id}><div><span className="pill">{item.platform}</span> <span className="kind">{item.kind === 'video' ? 'Video / post' : 'Profile'}</span> {Boolean(item.favorite)&&<Star size={13} fill="#e4b95f" color="#e4b95f" aria-label="Favourite"/>}<a href={item.url} onClick={e=>{e.preventDefault();request('open',{url:item.url});}}>{item.url} <ExternalLink size={13}/></a>
        {section==='Links' && <>{item.notes&&<div className="link-note">{item.notes}</div>}{item.tags&&<div className="tag-list">{item.tags.split(',').map(tag=><button key={tag} className="tag" onClick={()=>setSearch(tag.trim())}>{tag.trim()}</button>)}</div>}</>}
        </div><div className="link-actions">{section==='Links'&&<><button className="secondary icon-action" aria-label={item.favorite?'Remove favourite':'Add favourite'} aria-pressed={Boolean(item.favorite)} onClick={()=>request('edit',{id:item.id,notes:item.notes||'',tags:item.tags||'',favorite:!item.favorite})}><Star size={15} fill={item.favorite?'#e4b95f':'none'}/></button><button className="secondary" onClick={()=>setEditing({id:item.id,notes:item.notes||'',tags:item.tags||'',favorite:Boolean(item.favorite)})}>Edit</button></>}<button className="secondary" onClick={()=>{if(editing?.id===item.id)setEditing(null);request('remove',{id:item.id});}}>Remove</button></div></div>)}</div> : <div className="empty">{store.links.length?'No links match the selected filters.':'No links saved yet. Add your first video or profile above.'}</div>}
    </section>}
    {(section === 'Dashboard' || section === 'Simulator') && <section className="panel"><div className="panel-heading"><div><h2><Play size={19}/> Engagement simulator</h2><p>Explore hypothetical growth without creating fake public engagement</p></div><span className="pill accent">SANDBOX</span></div><form onSubmit={runSimulation}><div className="target-grid">{[['views','Views',Eye],['likes','Likes',Heart],['followers','Followers',Users]].map(([key,label,Icon])=><label key={key}><span><Icon size={16}/>{label}</span><input type="number" min="0" max="1000000" step="1" required value={targets[key]} onChange={e=>setTargets(t=>({...t,[key]:e.target.value}))}/></label>)}</div><div className="form-footer"><p><ShieldCheck size={16}/> Numbers represent local sample data, not activity on TikTok, Instagram, YouTube or X.</p><button className="primary" type="submit"><Play size={16}/> Run simulation</button></div></form></section>}
    {section === 'Activity' && <section className="panel"><div className="panel-heading"><h2><ClipboardList size={19}/> Recent activity</h2></div>{store.simulations.length ? store.simulations.map(x=><div className="activity-line" key={x.id}><div><b>Engagement simulation</b><small>{new Date(x.createdAt).toLocaleString('en-GB')}</small></div><span>{format(x.views)} views · {format(x.likes)} likes · {format(x.followers)} followers</span></div>) : <div className="empty">No simulations recorded yet.</div>}</section>}
    {section === 'Settings' && <section className="panel"><div className="panel-heading"><h2><Settings size={19}/> Workspace preferences</h2></div><div className="settings-row"><div><b>Local storage</b><p>Saved links and simulation results stay in a local SQLite database. Avoid sensitive profile information.</p></div><button className="secondary" onClick={()=>request('clear')}>Clear data</button></div><div className="settings-row"><div><b>Data export</b><p>Download your local workspace as a JSON backup.</p></div><button className="secondary" onClick={()=>request('export')}>Export JSON</button></div><div className="settings-row"><div><b>Platform integrations</b><p>Official authenticated APIs are planned for future versions; no platform accounts are connected yet.</p></div><span className="pill">Planned</span></div></section>}
    <footer>© 2026 ARGUS Intelligence · ARGUS Social v0.3.0 · Intelligence through observation.</footer>
    </div></main></div>;
}
function Graph({series}) {
  if (!series) return <div className="graph-empty"><TrendingUp size={35}/><strong>No simulation data yet</strong><span>Run a simulation to populate this chart.</span></div>;
  const max = Math.max(1, ...series.map(x=>x.views)); const pts = series.map((p,i)=>`${12+(i/(series.length-1))*676},${205-(p.views/max)*178}`).join(' ');
  return <div className="graph"><div className="legend"><span className="legend-dot"/> Simulated views</div><svg viewBox="0 0 700 230" preserveAspectRatio="none" role="img" aria-label="Simulated cumulative view growth">{[27,71,116,160,205].map(y=><line key={y} x1="12" x2="688" y1={y} y2={y} stroke="#293344" strokeDasharray="4 6"/>)}<polygon points={`12,205 ${pts} 688,205`} fill="#10c69b" fillOpacity=".09"/><polyline points={pts} stroke="#28dbac" fill="none" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/></svg><div className="graph-axis"><span>START</span><span>SIMULATION PROGRESS</span><span>END</span></div></div>;
}
createRoot(document.getElementById('root')).render(<App/>);
