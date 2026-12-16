import { useEffect, useMemo, useState } from 'react';
import { apiRequest, authStore, signIn } from './api.js';
import {
  Activity, ArrowDownRight, ArrowRight, ArrowUpRight, Bell, CalendarDays,
  Check, CheckCheck, ChevronDown, ChevronLeft, ChevronRight, CircleHelp,
  Clock3, Command, Download, FileBarChart, Filter, Footprints, HeartPulse,
  LayoutDashboard, LogOut, Menu, MoreHorizontal, Plus, Search, Settings,
  ShieldCheck, Sparkles, Sun, Users, Wallet, Waves, X, Zap, Coffee,
  Moon, Droplets, Dumbbell, Award, BriefcaseBusiness, Building2, UserRound,
  CalendarCheck, ClipboardList, TrendingUp, CircleCheck, CircleAlert
} from 'lucide-react';

const nav = [
  { label: 'Overview', icon: LayoutDashboard },
  { label: 'People', icon: Users },
  { label: 'Attendance', icon: Clock3 },
  { label: 'Time off', icon: CalendarDays, count: '4' },
  { label: 'Permissions', icon: ClipboardList },
  { label: 'Wellness', icon: HeartPulse },
  { label: 'Recognition', icon: Award },
  { label: 'Reports', icon: FileBarChart },
];
const people = [
  { name: 'Olivia Rhye', role: 'Product Designer', team: 'Design', status: 'Present', initials: 'OR', color: 'lilac' },
  { name: 'Phoenix Baker', role: 'Engineering Lead', team: 'Engineering', status: 'Present', initials: 'PB', color: 'peach' },
  { name: 'Lana Steiner', role: 'People Partner', team: 'People', status: 'On leave', initials: 'LS', color: 'mint' },
  { name: 'Demi Wilkinson', role: 'Frontend Engineer', team: 'Engineering', status: 'Present', initials: 'DW', color: 'blue' },
  { name: 'Candice Wu', role: 'UX Researcher', team: 'Design', status: 'Remote', initials: 'CW', color: 'rose' },
];
const requests = [
  { name: 'Olivia Rhye', type: 'Annual leave', dates: '18–19 Dec, 2026', days: '2 days', initials: 'OR', color: 'lilac' },
  { name: 'Phoenix Baker', type: 'Sick leave', dates: '19 Dec, 2026', days: '1 day', initials: 'PB', color: 'peach' },
  { name: 'Demi Wilkinson', type: 'Early departure', dates: '19 Dec, 2026 · 3:30 PM', days: 'Permission', initials: 'DW', color: 'blue' },
];
const wellness = [
  { label: 'Daily steps', value: '7,240', target: '8,000 steps', pct: 90, icon: Footprints, tone: 'green' },
  { label: 'Sleep', value: '7h 20m', target: '8 hours', pct: 92, icon: Moon, tone: 'violet' },
  { label: 'Water intake', value: '1.8 L', target: '2.5 litres', pct: 72, icon: Droplets, tone: 'blue' },
  { label: 'Workouts', value: '32 min', target: '30 minutes', pct: 100, icon: Dumbbell, tone: 'orange' },
];
const tabs = ['All', 'Pending', 'Approved', 'Declined'];

function Avatar({ initials, color = 'lilac', size = '' }) {
  return <span className={`avatar ${color} ${size}`}>{initials}</span>;
}
function Capsule({ children, active, onClick }) {
  return <button className={`capsule ${active ? 'active' : ''}`} onClick={onClick}>{children}</button>;
}
function StatCard({ label, value, note, trend, icon: Icon, tint }) {
  return <div className="stat-card">
    <div className="stat-top"><span>{label}</span><span className={`stat-icon ${tint}`}><Icon size={17}/></span></div>
    <div className="stat-value">{value}</div>
    <div className="stat-note"><span className="trend"><ArrowUpRight size={13}/>{trend}</span><span>{note}</span></div>
  </div>;
}
function SectionTitle({ title, subtitle, action }) {
  return <div className="section-title"><div><h2>{title}</h2>{subtitle && <p>{subtitle}</p>}</div>{action}</div>;
}

function LoginScreen({ onLogin }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const submit = async (event) => {
    event.preventDefault(); setBusy(true); setError('');
    try { await onLogin(email, password); }
    catch (err) { setError(err.message || 'Unable to sign in.'); }
    finally { setBusy(false); }
  };
  return <div className="login-screen"><form className="login-card" onSubmit={submit}>
    <div className="brand-mark login-mark"><Waves size={22}/></div>
    <span className="eyebrow">PEOPLEFLOW WORKSPACE</span><h1>Welcome back.</h1>
    <p>Sign in to manage your people and your day.</p>
    <label>Work email<input type="email" autoComplete="username" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@company.com"/></label>
    <label>Password<input type="password" autoComplete="current-password" required minLength={8} value={password} onChange={e=>setPassword(e.target.value)} placeholder="Enter your password"/></label>
    {error && <div className="login-error" role="alert">{error}</div>}
    <button className="button primary login-submit" disabled={busy}>{busy?'Signing in…':'Sign in'} <ArrowRight size={15}/></button>
    <small>Use your company workspace account.</small>
  </form></div>;
}
export default function App() {
  const [active, setActive] = useState('Overview');
  const [mobileOpen, setMobileOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [filter, setFilter] = useState('All');
  const [checkedIn, setCheckedIn] = useState(false);
  const [currentUser, setCurrentUser] = useState(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [toast, setToast] = useState('');
  const [approved, setApproved] = useState([]);
  const [selectedRange, setSelectedRange] = useState('This week');
  const [showProfile, setShowProfile] = useState(false);
  const [employees, setEmployees] = useState([]);
  const [peopleLoading, setPeopleLoading] = useState(false);
  const [showEmployeeForm, setShowEmployeeForm] = useState(false);
  const [employeeSaving, setEmployeeSaving] = useState(false);
  const [employeeForm, setEmployeeForm] = useState({ full_name: '', email: '', temporary_password: '', role: 'employee', department: '', designation: '', manager_id: '' });
  const [leaveTypes, setLeaveTypes] = useState([]);
  const [leaveRequests, setLeaveRequests] = useState([]);
  const [showLeaveForm, setShowLeaveForm] = useState(false);
  const [leaveSaving, setLeaveSaving] = useState(false);
  const [leaveForm, setLeaveForm] = useState({ leave_type_id: '', start_date: '', end_date: '', reason: '' });
  const [teamAttendance, setTeamAttendance] = useState([]);
  const [attendanceLoading, setAttendanceLoading] = useState(false);
  const [permissionRequests, setPermissionRequests] = useState([]);
  const [showPermissionForm, setShowPermissionForm] = useState(false);
  const [permissionSaving, setPermissionSaving] = useState(false);
  const [permissionForm, setPermissionForm] = useState({ request_type: 'late_arrival', request_date: '', start_time: '', end_time: '', reason: '' });
  const [wellnessGoals, setWellnessGoals] = useState([]);
  const [wellnessEntries, setWellnessEntries] = useState([]);
  const [showMetricForm, setShowMetricForm] = useState(false);
  const [metricSaving, setMetricSaving] = useState(false);
  const [metricForm, setMetricForm] = useState({metric:'steps',value:'',unit:'steps',recorded_at:new Date().toISOString().slice(0,16)});
  const [showGoalForm, setShowGoalForm] = useState(false);
  const [goalSaving, setGoalSaving] = useState(false);
  const [goalForm, setGoalForm] = useState({metric:'steps',target_value:'8000',unit:'steps',period:'daily',scope:'company',department:'',starts_on:new Date().toISOString().slice(0,10)});
  const [myAwards, setMyAwards] = useState([]);
  const [awardTiers, setAwardTiers] = useState([]);
  const [awardRules, setAwardRules] = useState([]);
  const [showAwardRuleForm, setShowAwardRuleForm] = useState(false);
  const [awardRuleSaving, setAwardRuleSaving] = useState(false);
  const [awardRuleForm, setAwardRuleForm] = useState({name:'',metric:'steps',threshold:'8000',evaluation_period:'weekly',points:'100',is_automatic:false});

  const notify = (message) => { setToast(message); window.setTimeout(() => setToast(''), 2600); };
  useEffect(() => {
    if (!authStore.getToken()) { setAuthLoading(false); return; }
    apiRequest('/auth/me').then(setCurrentUser).catch(() => authStore.clear()).finally(() => setAuthLoading(false));
  }, []);
  useEffect(() => {
    if (!currentUser) return;
    apiRequest('/attendance/me?limit=1').then(records => {
      const now = new Date();
      const today = now.toISOString().slice(0,10);
      setCheckedIn(Boolean(records?.[0] && records[0].work_date === today && !records[0].check_out_at));
    }).catch(() => {});
  }, [currentUser]);
  const handleLogin = async (email, password) => setCurrentUser(await signIn(email, password));
  const handleLogout = () => { authStore.clear(); setCurrentUser(null); setCheckedIn(false); setEmployees([]); };
  const canManagePeople = ['hr', 'company_admin'].includes(currentUser?.role);
  const canViewPeople = ['manager', 'hr', 'company_admin'].includes(currentUser?.role);
  const loadEmployees = async () => {
    if (!canViewPeople) return;
    setPeopleLoading(true);
    try { setEmployees(await apiRequest('/employees?search=' + encodeURIComponent(query))); }
    catch (err) { notify(err.message); }
    finally { setPeopleLoading(false); }
  };
  useEffect(() => { if (currentUser && canViewPeople && (active === 'People' || active === 'Overview')) loadEmployees(); }, [currentUser, active, query]);
  const saveEmployee = async (event) => {
    event.preventDefault(); setEmployeeSaving(true);
    try {
      await apiRequest('/employees', { method: 'POST', body: JSON.stringify({ ...employeeForm, department: employeeForm.department.trim() || null, designation: employeeForm.designation.trim() || null, manager_id: employeeForm.manager_id ? Number(employeeForm.manager_id) : null }) });
      setEmployeeForm({ full_name: '', email: '', temporary_password: '', role: 'employee', department: '', designation: '', manager_id: '' });
      setShowEmployeeForm(false); await loadEmployees(); notify('Employee added to your workspace');
    } catch (err) { notify(err.message); }
    finally { setEmployeeSaving(false); }
  };
  const filteredPeople = useMemo(() => employees.map(e => ({ id:e.id, name:e.full_name, email:e.email, role:e.designation || e.role, team:e.department || 'Unassigned', status:e.is_active?'Active':'Inactive', initials:e.full_name.split(' ').map(x=>x[0]).slice(0,2).join('').toUpperCase(), color:'mint' })), [employees]);
  const visibleNav = nav.filter(item => item.label !== 'People' || canViewPeople);
  const canReviewRequests = ['manager', 'hr', 'company_admin'].includes(currentUser?.role);
  const loadAttendance = async () => {
    setAttendanceLoading(true);
    try {
      const today = new Date().toISOString().slice(0,10);
      const rows = canReviewRequests ? await apiRequest('/attendance?work_date='+today) : await apiRequest('/attendance/me?limit=30');
      setTeamAttendance(rows);
    } catch(err) { notify(err.message); } finally { setAttendanceLoading(false); }
  };
  useEffect(() => { if (currentUser && (active === 'Attendance' || active === 'Overview')) loadAttendance(); }, [currentUser, active]);
  const loadLeave = async () => {
    const [types, mine, queue] = await Promise.all([
      apiRequest('/leave-types'), apiRequest('/leave-requests/me'),
      canReviewRequests ? apiRequest('/leave-requests') : Promise.resolve([])
    ]);
    setLeaveTypes(types);
    const byId = new Map(); [...mine, ...queue].forEach(item => byId.set(item.id, item));
    setLeaveRequests([...byId.values()].sort((a,b)=>new Date(b.created_at)-new Date(a.created_at)));
  };
  useEffect(() => { if (currentUser && active === 'Time off') loadLeave().catch(err => notify(err.message)); }, [currentUser, active]);
  const submitLeave = async event => {
    event.preventDefault(); setLeaveSaving(true);
    try { await apiRequest('/leave-requests',{method:'POST',body:JSON.stringify({...leaveForm,leave_type_id:Number(leaveForm.leave_type_id)})});
      setShowLeaveForm(false); setLeaveForm({leave_type_id:'',start_date:'',end_date:'',reason:''});
      await loadLeave(); notify('Leave request submitted');
    } catch(err) { notify(err.message); } finally { setLeaveSaving(false); }
  };
  const decideLeave = async (id, decision) => {
    try { await apiRequest('/leave-requests/'+id+'/decision',{method:'POST',body:JSON.stringify({status:decision})}); await loadLeave(); notify('Leave request '+decision); }
    catch(err) { notify(err.message); }
  };
  const loadWellness = async () => {
    const [goals,entries] = await Promise.all([apiRequest('/wellness/goals'),apiRequest('/wellness/entries/me')]);
    setWellnessGoals(goals); setWellnessEntries(entries);
  };
  useEffect(() => { if (currentUser && active === 'Wellness') loadWellness().catch(err=>notify(err.message)); }, [currentUser, active]);
  const saveWellnessGoal = async event => {
    event.preventDefault(); setGoalSaving(true);
    try { await apiRequest('/wellness/goals',{method:'POST',body:JSON.stringify({...goalForm,target_value:Number(goalForm.target_value),department:goalForm.scope==='department'?goalForm.department:null})});
      setShowGoalForm(false); await loadWellness(); notify('Wellness goal assigned');
    } catch(err) { notify(err.message); } finally { setGoalSaving(false); }
  };
  const saveMetric = async event => {
    event.preventDefault(); setMetricSaving(true);
    try { await apiRequest('/wellness/entries',{method:'POST',body:JSON.stringify({...metricForm,value:Number(metricForm.value),recorded_at:new Date(metricForm.recorded_at).toISOString(),source:'manual'})});
      setShowMetricForm(false); setMetricForm({metric:'steps',value:'',unit:'steps',recorded_at:new Date().toISOString().slice(0,16)});
      await loadWellness(); notify('Wellness entry saved');
    } catch(err) { notify(err.message); } finally { setMetricSaving(false); }
  };
  const loadAwards = async () => {
    const awards = await apiRequest('/awards/me');
    setMyAwards(awards);
    if (canManagePeople) {
      const [tiers,rules] = await Promise.all([apiRequest('/awards/tiers'),apiRequest('/awards/rules')]);
      setAwardTiers(tiers); setAwardRules(rules);
    }
  };
  useEffect(() => { if (currentUser && active === 'Recognition') loadAwards().catch(err=>notify(err.message)); }, [currentUser, active]);
  const saveAwardRule = async event => {
    event.preventDefault(); setAwardRuleSaving(true);
    try { await apiRequest('/awards/rules',{method:'POST',body:JSON.stringify({...awardRuleForm,threshold:Number(awardRuleForm.threshold),points:Number(awardRuleForm.points)})});
      setAwardRuleForm({name:'',metric:'steps',threshold:'8000',evaluation_period:'weekly',points:'100',is_automatic:false});
      setShowAwardRuleForm(false); await loadAwards(); notify('Award rule created');
    } catch(err) { notify(err.message); } finally { setAwardRuleSaving(false); }
  };
  const loadPermissions = async () => {
    const [mine, queue] = await Promise.all([apiRequest('/permissions/me'), canReviewRequests ? apiRequest('/permissions') : Promise.resolve([])]);
    const byId = new Map(); [...mine, ...queue].forEach(item => byId.set(item.id,item));
    setPermissionRequests([...byId.values()].sort((a,b)=>new Date(b.created_at)-new Date(a.created_at)));
  };
  useEffect(() => { if (currentUser && active === 'Permissions') loadPermissions().catch(err=>notify(err.message)); }, [currentUser, active]);
  const submitPermission = async event => {
    event.preventDefault(); setPermissionSaving(true);
    try { await apiRequest('/permissions',{method:'POST',body:JSON.stringify({...permissionForm,start_time:permissionForm.start_time||null,end_time:permissionForm.end_time||null})});
      setShowPermissionForm(false); setPermissionForm({request_type:'late_arrival',request_date:'',start_time:'',end_time:'',reason:''});
      await loadPermissions(); notify('Permission request submitted');
    } catch(err) { notify(err.message); } finally { setPermissionSaving(false); }
  };
  const decidePermission = async (id, decision) => {
    try { await apiRequest('/permissions/'+id+'/decision',{method:'POST',body:JSON.stringify({status:decision})}); await loadPermissions(); notify('Permission request '+decision); }
    catch(err) { notify(err.message); }
  };
  const cancelLeave = async id => {
    try { await apiRequest('/leave-requests/'+id+'/cancel',{method:'POST'}); await loadLeave(); notify('Leave request cancelled'); }
    catch(err) { notify(err.message); }
  };

  const sidebar = <aside className={`sidebar ${mobileOpen ? 'open' : ''}`}>
    <div className="brand"><div className="brand-mark"><Waves size={21}/></div><span>peopleflow</span><button className="mobile-close" onClick={() => setMobileOpen(false)}><X size={18}/></button></div>
    <div className="workspace"><div className="workspace-logo"><Building2 size={17}/></div><div><strong>Acme Studio</strong><small>Workspace</small></div><ChevronDown size={15} className="muted-icon"/></div>
    <div className="nav-label">WORKSPACE</div>
    <nav>{visibleNav.map(item => { const Icon = item.icon; return <button key={item.label} className={`nav-item ${active === item.label ? 'selected' : ''}`} onClick={() => { setActive(item.label); setMobileOpen(false); }}><Icon size={18}/><span>{item.label}</span>{item.count && <small className="nav-count">{item.count}</small>}</button>; })}</nav>
    <div className="nav-label manage-label">MANAGE</div>
    <nav>
      <button className={`nav-item ${active === 'Announcements' ? 'selected' : ''}`} onClick={() => setActive('Announcements')}><Bell size={18}/><span>Announcements</span></button>
      <button className={`nav-item ${active === 'Settings' ? 'selected' : ''}`} onClick={() => setActive('Settings')}><Settings size={18}/><span>Settings</span></button>
    </nav>
    <div className="sidebar-bottom">
      <div className="help-card"><div className="help-icon"><CircleHelp size={17}/></div><strong>Need a hand?</strong><p>Visit our help centre for quick answers.</p><button onClick={() => notify('Help centre is coming soon')}>Get support <ArrowRight size={13}/></button></div>
      <button className="profile-switch" onClick={() => setShowProfile(!showProfile)}><Avatar initials="JD" color="green" /><span><strong>{currentUser?.full_name || 'Workspace user'}</strong><small>{currentUser?.role || 'Employee'}</small></span><MoreHorizontal size={18}/></button>
      {showProfile && <div className="profile-menu"><button onClick={() => notify('Profile settings opened')}>My profile</button><button onClick={handleLogout}>Sign out</button></div>}
    </div>
  </aside>;

  const header = <header className="topbar">
    <div className="top-left"><button className="menu-toggle" onClick={() => setMobileOpen(true)}><Menu size={20}/></button><div className="breadcrumbs">Workspace <ChevronRight size={14}/> <strong>{active}</strong></div></div>
    <div className="top-actions"><div className="search-box"><Search size={16}/><input placeholder="Search anything..." value={query} onChange={e => setQuery(e.target.value)}/><kbd>⌘ K</kbd></div><button className="icon-button notification" onClick={() => notify('You’re all caught up!')}><Bell size={18}/><i/></button><span className="top-divider"/><button className="top-user" onClick={() => setShowProfile(!showProfile)}><Avatar initials="JD" color="green"/><ChevronDown size={14}/></button></div>
  </header>;

  const overview = <div className="page-content">
    <div className="welcome-row"><div><div className="eyebrow"><Sun size={14}/> THURSDAY, DECEMBER 17, 2026</div><h1>Good morning, Jamie <span>✦</span></h1><p>Here’s what’s happening with your team today.</p></div>{canManagePeople && <button className="button primary" onClick={() => setShowEmployeeForm(true)}><Plus size={16}/> Add employee</button>}</div>
    <div className="stats-grid">
      <StatCard label="Total employees" value="248" trend="+12.5%" note="vs last month" icon={Users} tint="mint"/>
      <StatCard label="Present today" value={teamAttendance.filter(r=>r.status==="present").length.toString()} trend="Live" note="recorded check-ins" icon={CalendarCheck} tint="blue"/>
      <StatCard label="On leave" value="18" trend="2.1%" note="of total workforce" icon={Sun} tint="peach"/>
      <StatCard label="Pending requests" value="14" trend="Needs attention" note="across your teams" icon={Clock3} tint="violet"/>
    </div>
    <div className="main-grid">
      <section className="panel attendance-panel">
        <SectionTitle title="Attendance overview" subtitle="A quick look at today's team attendance" action={<button className="text-button" onClick={() => setActive('Attendance')}>View report <ArrowRight size={14}/></button>}/>
        <div className="attendance-summary"><div className="donut-wrap"><div className="donut"><div><strong>88.3%</strong><small>Attendance</small></div></div></div><div className="attendance-legend"><div><i className="dot green-dot"/><span>Present</span><strong>219</strong></div><div><i className="dot yellow-dot"/><span>On leave</span><strong>18</strong></div><div><i className="dot grey-dot"/><span>Absent</span><strong>11</strong></div></div></div>
        <div className="chart-caption"><span><TrendingUp size={14}/> Attendance trend</span><div className="capsule-group">{['Week','Month'].map(x => <Capsule key={x} active={selectedRange === (x === 'Week' ? 'This week' : 'This month')} onClick={() => setSelectedRange(x === 'Week' ? 'This week' : 'This month')}>{x}</Capsule>)}</div></div>
        <div className="bar-chart">{[68,82,74,93,85,98,78].map((v,i)=><div className="bar-col" key={i}><div className="bar-track"><div className={i===3?'bar-fill highlight':'bar-fill'} style={{height:`${v}%`}}/></div><small>{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][i]}</small></div>)}</div>
      </section>
      <section className="panel requests-panel">
        <SectionTitle title="Needs your attention" subtitle="Requests waiting for review" action={<span className="count-pill">4 new</span>}/>
        <div className="request-list">{requests.map((r,i)=><div className="request-row" key={r.name}><Avatar initials={r.initials} color={r.color}/><div className="request-info"><strong>{r.name}</strong><span>{r.type} · {r.dates}</span></div><div className="request-actions"><button className="approve-btn" onClick={()=>{setApproved([...approved,r.name]);notify(`${r.name}'s request approved`);}} aria-label="Approve request"><Check size={15}/></button><button className="more-btn" onClick={()=>notify(`Opened request from ${r.name}`)}><MoreHorizontal size={17}/></button></div></div>)}</div>
        <button className="panel-footer-link" onClick={()=>setActive('Time off')}>Review all requests <ArrowRight size={14}/></button>
      </section>
    </div>
    <div className="bottom-grid">
      <section className="panel people-panel">
        <SectionTitle title="Your people" subtitle="A snapshot of your growing team" action={<button className="text-button" onClick={()=>setActive('People')}>View directory <ArrowRight size={14}/></button>}/>
        <div className="table-wrap"><table><thead><tr><th>EMPLOYEE</th><th>TEAM</th><th>STATUS</th><th/></tr></thead><tbody>{filteredPeople.slice(0,4).map(p=><tr key={p.name}><td><div className="person-cell"><Avatar initials={p.initials} color={p.color}/><div><strong>{p.name}</strong><small>{p.role}</small></div></div></td><td>{p.team}</td><td><span className={`status ${p.status==='Present'?'success':p.status==='On leave'?'warning':'info'}`}>{p.status}</span></td><td><button className="more-btn" onClick={()=>notify(`Viewing ${p.name}`)}><MoreHorizontal size={17}/></button></td></tr>)}</tbody></table></div>
      </section>
      <section className="panel wellness-panel">
        <SectionTitle title="Team wellness" subtitle="Weekly participation" action={<button className="text-button" onClick={()=>setActive('Wellness')}>Explore <ArrowRight size={14}/></button>}/>
        <div className="wellness-score"><div className="score-ring"><strong>76</strong><small>/ 100</small></div><div><strong>Looking good!</strong><p>Your team is building healthy habits. Keep it going.</p><span className="trend"><ArrowUpRight size={13}/> 8% this week</span></div></div>
        <div className="mini-metrics"><div><Footprints size={15}/><span>Steps goal</span><strong>82%</strong></div><div><Moon size={15}/><span>Sleep goal</span><strong>71%</strong></div><div><Droplets size={15}/><span>Water goal</span><strong>68%</strong></div></div>
      </section>
    </div>
    <div className="demo-note"><ShieldCheck size={14}/> Preview workspace · Sample data for demonstration</div>
  </div>;

  const peoplePage = <div className="page-content">
    <SectionTitle title="People" subtitle="Manage your people, teams and employee information." action={canManagePeople && <button className="button primary" onClick={()=>setShowEmployeeForm(true)}><Plus size={16}/> Add employee</button>}/>
    <div className="toolbar panel"><div className="search-box inline-search"><Search size={16}/><input placeholder="Search employees..." value={query} onChange={e=>setQuery(e.target.value)}/></div><button className="button secondary" onClick={()=>notify('Filters opened')}><Filter size={15}/> Filters</button><button className="button secondary" onClick={()=>notify('Export prepared')}><Download size={15}/> Export</button></div>
    <div className="panel directory-panel"><div className="table-wrap"><table><thead><tr><th>EMPLOYEE</th><th>TEAM</th><th>DESIGNATION</th><th>STATUS</th><th/></tr></thead><tbody>{filteredPeople.map(p=><tr key={p.id}><td><div className="person-cell"><Avatar initials={p.initials} color={p.color}/><div><strong>{p.name}</strong><small>{p.email}</small></div></div></td><td>{p.team}</td><td>{p.role}</td><td><span className={`status ${p.status==='Present'?'success':p.status==='On leave'?'warning':'info'}`}>{p.status}</span></td><td><button className="more-btn" onClick={()=>notify(`Opened ${p.name}'s profile`)}><MoreHorizontal size={17}/></button></td></tr>)}</tbody></table></div><div className="pagination"><span>{peopleLoading ? 'Loading people…' : 'Showing ' + filteredPeople.length + ' employees'}</span><div><button disabled><ChevronLeft size={15}/></button><button className="page-active">1</button><button>2</button><button>3</button><button><ChevronRight size={15}/></button></div></div></div>
  </div>;

  const attendancePage = <div className="page-content">
    <SectionTitle title="Attendance" subtitle="Keep track of working hours and daily attendance." action={<button className="button secondary" onClick={()=>notify("Attendance export will be available with reports.")}><Download size={15}/> Export report</button>}/>
    <div className="stats-grid three"><StatCard label="Present today" value={teamAttendance.filter(r=>r.status==="present").length.toString()} trend="Live" note="recorded check-ins" icon={CalendarCheck} tint="mint"/><StatCard label="Open sessions" value={teamAttendance.filter(r=>!r.check_out_at).length.toString()} trend="Live" note="not checked out yet" icon={Clock3} tint="peach"/><StatCard label="Completed shifts" value={teamAttendance.filter(r=>r.check_out_at).length.toString()} trend="Today" note="checked-out records" icon={Activity} tint="blue"/></div>
    <div className="panel attendance-live"><div><span className="eyebrow">YOUR ATTENDANCE · TODAY</span><h2>{checkedIn?"You’re checked in":"You’re currently checked out"}</h2><p>{checkedIn?"Your workday is in progress. Remember to check out when you finish.":"Start your workday by checking in."}</p></div><div className="live-time"><Clock3 size={18}/><strong>{checkedIn?"Active":"— — : — —"}</strong><small>{checkedIn?"Checked in today":"No active session"}</small></div><button className={"button "+(checkedIn?"secondary":"primary")} onClick={async()=>{try{await apiRequest(checkedIn?"/attendance/check-out":"/attendance/check-in",{method:"POST"});setCheckedIn(!checkedIn);await loadAttendance();notify(checkedIn?"You have checked out":"You have checked in");}catch(err){notify(err.message);}}}>{checkedIn?"Check out":"Check in"} <ArrowRight size={15}/></button></div>
    <section className="panel"><SectionTitle title={canReviewRequests?"Team attendance":"My attendance history"} subtitle="Attendance records for today and recent workdays"/><div className="table-wrap"><table><thead><tr><th>EMPLOYEE</th><th>CHECK IN</th><th>CHECK OUT</th><th>WORK HOURS</th><th>STATUS</th></tr></thead><tbody>{teamAttendance.map(r=><tr key={r.id}><td><div className="person-cell"><Avatar initials={(r.employee_name||currentUser.full_name).split(" ").map(x=>x[0]).slice(0,2).join("").toUpperCase()} color="mint"/><div><strong>{r.employee_name||currentUser.full_name}</strong><small>{r.department||currentUser.email}</small></div></div></td><td>{new Date(r.check_in_at).toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"})}</td><td>{r.check_out_at?new Date(r.check_out_at).toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"}):"—"}</td><td>{r.working_minutes==null?"In progress":Math.floor(r.working_minutes/60)+"h "+(r.working_minutes%60)+"m"}</td><td><span className={"status "+(r.status==="present"?"success":"warning")}>{r.check_out_at?"Completed":"In progress"}</span></td></tr>)}{teamAttendance.length===0&&<tr><td colSpan={5} className="table-empty">{attendanceLoading?"Loading attendance…":"No attendance records found."}</td></tr>}</tbody></table></div></section>
  </div>;
  const visibleLeaveRequests = leaveRequests.filter(r => filter === 'All' || r.status === filter.toLowerCase() || (filter === 'Declined' && r.status === 'rejected'));
  const timeOffPage = <div className="page-content">
    <SectionTitle title="Time off" subtitle={canReviewRequests ? 'Review team requests and track your own time off.' : 'Request time away and follow every decision.'} action={<button className="button primary" onClick={()=>setShowLeaveForm(true)}><Plus size={16}/> Request time off</button>}/>
    <div className="panel leave-panel"><div className="request-tabs">{tabs.map(t=><Capsule key={t} active={filter===t} onClick={()=>setFilter(t)}>{t}</Capsule>)}</div>
      {visibleLeaveRequests.length===0 ? <div className="empty-state"><CalendarDays size={24}/><strong>No leave requests yet</strong><span>Your requests will appear here.</span></div> : visibleLeaveRequests.map(r=><div className="full-request" key={r.id}><div className="request-avatar">#{r.id}</div><div className="request-info"><strong>{leaveTypes.find(t=>t.id===r.leave_type_id)?.name || 'Leave request'}</strong><span>{r.start_date} – {r.end_date} · {r.reason}</span></div><span className={'status '+(r.status==='approved'?'success':r.status==='rejected'?'danger':'warning')}>{r.status}</span>
        {r.status==='pending' && <div className="row-actions">{canReviewRequests ? <><button className="button tiny secondary" onClick={()=>decideLeave(r.id,'rejected')}>Decline</button><button className="button tiny primary" onClick={()=>decideLeave(r.id,'approved')}>Approve</button></> : <button className="button tiny secondary" onClick={()=>cancelLeave(r.id)}>Cancel</button>}</div>}</div>)}</div>
    {showLeaveForm && <div className="employee-modal-backdrop" onClick={()=>setShowLeaveForm(false)}><form className="employee-modal" onSubmit={submitLeave} onClick={e=>e.stopPropagation()}>
      <div className="employee-modal-head"><div><h2>Request time off</h2><p>Choose a leave type and dates for your request.</p></div><button type="button" onClick={()=>setShowLeaveForm(false)}><X size={18}/></button></div>
      <label>Leave type<select required value={leaveForm.leave_type_id} onChange={e=>setLeaveForm({...leaveForm,leave_type_id:e.target.value})}><option value="">Select leave type</option>{leaveTypes.map(t=><option key={t.id} value={t.id}>{t.name} · {t.annual_allowance} days/year</option>)}</select></label>
      <div className="employee-modal-grid"><label>From<input type="date" required value={leaveForm.start_date} onChange={e=>setLeaveForm({...leaveForm,start_date:e.target.value})}/></label><label>To<input type="date" min={leaveForm.start_date} required value={leaveForm.end_date} onChange={e=>setLeaveForm({...leaveForm,end_date:e.target.value})}/></label></div>
      <label>Reason<textarea required minLength={3} maxLength={2000} rows={3} value={leaveForm.reason} onChange={e=>setLeaveForm({...leaveForm,reason:e.target.value})}/></label>
      <div className="employee-modal-actions"><button type="button" className="button secondary" onClick={()=>setShowLeaveForm(false)}>Cancel</button><button className="button primary" disabled={leaveSaving}>{leaveSaving?'Submitting…':'Submit request'} <ArrowRight size={15}/></button></div>
    </form></div>}</div>;

  const wellnessPage = <div className="page-content">
    <SectionTitle title="Wellness" subtitle="Track your habits and make progress towards your active goals." action={<div className="section-actions">{canManagePeople&&<button className="button secondary" onClick={()=>setShowGoalForm(true)}><Plus size={16}/> Assign goal</button>}<button className="button primary" onClick={()=>setShowMetricForm(true)}><Plus size={16}/> Log a metric</button></div>}/>
    <div className="wellness-grid">{wellnessGoals.map(goal=>{const entry=wellnessEntries.find(item=>item.metric===goal.metric);const current=entry?Number(entry.value):0;const target=Number(goal.target_value)||1;const pct=Math.min(100,Math.round(current/target*100));return <div className="wellness-metric panel" key={goal.id}><div className="metric-head"><span className="metric-icon green"><HeartPulse size={18}/></span><span className="source-tag">{goal.scope}</span></div><span className="metric-label">{goal.metric}</span><strong className="metric-value">{entry?entry.value+" "+entry.unit:"No entry yet"}</strong><span className="metric-target">Goal: {goal.target_value} {goal.unit} · {goal.period}</span><div className="progress-track"><div className="progress-fill green" style={{width:pct+"%"}}/></div><div className="metric-bottom"><span>{pct}% completed</span><span className="source-tag">{entry?.source||"Waiting for data"}</span></div></div>})}</div>
    {wellnessGoals.length===0 && <div className="panel empty-state"><HeartPulse size={24}/><strong>No active wellness goals</strong><span>Your HR team has not assigned goals yet.</span></div>}
    {showGoalForm && <div className="employee-modal-backdrop" onClick={()=>setShowGoalForm(false)}><form className="employee-modal" onSubmit={saveWellnessGoal} onClick={e=>e.stopPropagation()}>
      <div className="employee-modal-head"><div><h2>Assign a wellness goal</h2><p>Set a company-wide or department target.</p></div><button type="button" onClick={()=>setShowGoalForm(false)}><X size={18}/></button></div>
      <label>Metric<select value={goalForm.metric} onChange={e=>setGoalForm({...goalForm,metric:e.target.value,unit:e.target.value==="steps"?"steps":e.target.value==="sleep"?"hours":e.target.value==="water"?"litres":"minutes"})}><option value="steps">Steps</option><option value="sleep">Sleep</option><option value="water">Water</option><option value="workouts">Workouts</option></select></label>
      <div className="employee-modal-grid"><label>Target<input type="number" min="0.1" step="any" required value={goalForm.target_value} onChange={e=>setGoalForm({...goalForm,target_value:e.target.value})}/></label><label>Unit<input required value={goalForm.unit} onChange={e=>setGoalForm({...goalForm,unit:e.target.value})}/></label></div>
      <div className="employee-modal-grid"><label>Period<select value={goalForm.period} onChange={e=>setGoalForm({...goalForm,period:e.target.value})}><option value="daily">Daily</option><option value="weekly">Weekly</option><option value="monthly">Monthly</option></select></label><label>Scope<select value={goalForm.scope} onChange={e=>setGoalForm({...goalForm,scope:e.target.value})}><option value="company">Company</option><option value="department">Department</option></select></label></div>
      {goalForm.scope==="department" && <label>Department<input required value={goalForm.department} onChange={e=>setGoalForm({...goalForm,department:e.target.value})}/></label>}
      <label>Starts on<input type="date" required value={goalForm.starts_on} onChange={e=>setGoalForm({...goalForm,starts_on:e.target.value})}/></label>
      <div className="employee-modal-actions"><button type="button" className="button secondary" onClick={()=>setShowGoalForm(false)}>Cancel</button><button className="button primary" disabled={goalSaving}>{goalSaving?"Saving…":"Assign goal"} <ArrowRight size={15}/></button></div>
    </form></div>}
    {showMetricForm && <div className="employee-modal-backdrop" onClick={()=>setShowMetricForm(false)}><form className="employee-modal" onSubmit={saveMetric} onClick={e=>e.stopPropagation()}>
      <div className="employee-modal-head"><div><h2>Log a wellness metric</h2><p>Add a manual entry to your wellness history.</p></div><button type="button" onClick={()=>setShowMetricForm(false)}><X size={18}/></button></div>
      <label>Metric<select value={metricForm.metric} onChange={e=>setMetricForm({...metricForm,metric:e.target.value,unit:e.target.value==="steps"?"steps":e.target.value==="sleep"?"hours":e.target.value==="water"?"litres":"minutes"})}><option value="steps">Steps</option><option value="sleep">Sleep</option><option value="water">Water</option><option value="workouts">Workouts</option></select></label>
      <div className="employee-modal-grid"><label>Value<input type="number" min="0.1" step="any" required value={metricForm.value} onChange={e=>setMetricForm({...metricForm,value:e.target.value})}/></label><label>Unit<input required value={metricForm.unit} onChange={e=>setMetricForm({...metricForm,unit:e.target.value})}/></label></div>
      <label>Recorded at<input type="datetime-local" required value={metricForm.recorded_at} onChange={e=>setMetricForm({...metricForm,recorded_at:e.target.value})}/></label>
      <div className="employee-modal-actions"><button type="button" className="button secondary" onClick={()=>setShowMetricForm(false)}>Cancel</button><button className="button primary" disabled={metricSaving}>{metricSaving?"Saving…":"Save entry"} <ArrowRight size={15}/></button></div>
    </form></div>}</div>;
  const recognitionPage = <div className="page-content">
    <SectionTitle title="Recognition" subtitle="Celebrate progress and see the awards you have earned." action={canManagePeople && <button className="button primary" onClick={()=>setShowAwardRuleForm(true)}><Plus size={16}/> Create award rule</button>}/>
    {canManagePeople && <div className="panel"><SectionTitle title="Award rules" subtitle="Configured recognition criteria"/>{awardRules.length===0?<div className="empty-state"><Award size={24}/><strong>No award rules yet</strong><span>Create a rule to start recognizing achievements.</span></div>:awardRules.map(rule=><div className="full-request" key={rule.id}><div className="request-avatar">+{rule.points}</div><div className="request-info"><strong>{rule.name}</strong><span>{rule.metric} · {rule.threshold} · {rule.evaluation_period}</span></div><span className="status success">{rule.is_automatic?"Automatic":"Manual"}</span></div>)}</div>}
    {canManagePeople && <div className="panel"><SectionTitle title="Award tiers" subtitle="Points needed to reach each recognition level"/>{awardTiers.length===0?<div className="empty-hint">No tiers configured yet.</div>:awardTiers.map(tier=><div className="full-request" key={tier.id}><div className="request-avatar">✦</div><div className="request-info"><strong>{tier.name}</strong><span>{tier.code}</span></div><span className="status success">{tier.points_required} pts</span></div>)}</div>}
    <div className="panel"><SectionTitle title="My recognition" subtitle="Awards issued to your account"/>{myAwards.length===0?<div className="empty-state"><Award size={24}/><strong>No awards yet</strong><span>Your achievements will appear here.</span></div>:myAwards.map(award=><div className="full-request" key={award.id}><div className="request-avatar">✦</div><div className="request-info"><strong>{award.reason}</strong><span>{award.period_key} · {new Date(award.created_at).toLocaleDateString()}</span></div><span className="award-chip gold-chip">+{award.points} pts</span></div>)}</div>
    {showAwardRuleForm && <div className="employee-modal-backdrop" onClick={()=>setShowAwardRuleForm(false)}><form className="employee-modal" onSubmit={saveAwardRule} onClick={e=>e.stopPropagation()}>
      <div className="employee-modal-head"><div><h2>Create award rule</h2><p>Define a simple achievement target.</p></div><button type="button" onClick={()=>setShowAwardRuleForm(false)}><X size={18}/></button></div>
      <label>Rule name<input required minLength={2} value={awardRuleForm.name} onChange={e=>setAwardRuleForm({...awardRuleForm,name:e.target.value})}/></label>
      <div className="employee-modal-grid"><label>Metric<select value={awardRuleForm.metric} onChange={e=>setAwardRuleForm({...awardRuleForm,metric:e.target.value})}><option value="steps">Steps</option><option value="sleep">Sleep</option><option value="water">Water</option><option value="workouts">Workouts</option></select></label><label>Target<input type="number" min="1" required value={awardRuleForm.threshold} onChange={e=>setAwardRuleForm({...awardRuleForm,threshold:e.target.value})}/></label></div>
      <div className="employee-modal-grid"><label>Period<select value={awardRuleForm.evaluation_period} onChange={e=>setAwardRuleForm({...awardRuleForm,evaluation_period:e.target.value})}><option value="daily">Daily</option><option value="weekly">Weekly</option><option value="monthly">Monthly</option><option value="quarterly">Quarterly</option></select></label><label>Points<input type="number" min="1" required value={awardRuleForm.points} onChange={e=>setAwardRuleForm({...awardRuleForm,points:e.target.value})}/></label></div>
      <div className="employee-modal-actions"><button type="button" className="button secondary" onClick={()=>setShowAwardRuleForm(false)}>Cancel</button><button className="button primary" disabled={awardRuleSaving}>{awardRuleSaving?"Saving…":"Save rule"} <ArrowRight size={15}/></button></div>
    </form></div>}</div>;
  const reportsPage = <div className="page-content"><SectionTitle title="Reports" subtitle="Understand trends across your people operations." action={<button className="button secondary" onClick={()=>notify('Report export prepared')}><Download size={15}/> Export report</button>}/><div className="report-grid">{[{icon:CalendarCheck,title:'Attendance report',desc:'Daily presence, working hours and punctuality.',tag:'Updated today'},{icon:CalendarDays,title:'Leave report',desc:'Leave balances, usage and upcoming absences.',tag:'Updated today'},{icon:HeartPulse,title:'Wellness report',desc:'Goal completion, engagement and challenge results.',tag:'Updated yesterday'},{icon:Award,title:'Recognition report',desc:'Award distribution, points and eligibility.',tag:'Updated yesterday'}].map((r,i)=>{const Icon=r.icon;return <div className="panel report-card" key={r.title}><span className="report-icon"><Icon size={19}/></span><h3>{r.title}</h3><p>{r.desc}</p><div><small>{r.tag}</small><button className="text-button" onClick={()=>notify(`${r.title} opened`)}>Open report <ArrowRight size={14}/></button></div></div>})}</div></div>;

  const permissionsPage = <div className="page-content">
    <SectionTitle title="Permissions" subtitle={canReviewRequests?'Review time adjustments and short absence requests.':'Request a late arrival, early departure or short absence.'} action={<button className="button primary" onClick={()=>setShowPermissionForm(true)}><Plus size={16}/> New request</button>}/>
    <div className="panel leave-panel"><div className="request-tabs">{tabs.map(t=><Capsule key={t} active={filter===t} onClick={()=>setFilter(t)}>{t}</Capsule>)}</div>
      {permissionRequests.filter(r=>filter==='All'||r.status===filter.toLowerCase()||(filter==='Declined'&&r.status==='rejected')).length===0 ? <div className="empty-state"><ClipboardList size={24}/><strong>No permission requests</strong><span>New requests will appear here.</span></div> : permissionRequests.filter(r=>filter==='All'||r.status===filter.toLowerCase()||(filter==='Declined'&&r.status==='rejected')).map(r=><div className="full-request" key={r.id}><div className="request-avatar">#{r.id}</div><div className="request-info"><strong>{r.request_type.replace('_',' ')}</strong><span>{r.request_date} · {r.start_time||'Time not specified'}{r.end_time?' – '+r.end_time:''} · {r.reason}</span></div><span className={'status '+(r.status==='approved'?'success':r.status==='rejected'?'danger':'warning')}>{r.status}</span>{r.status==='pending'&&canReviewRequests&&<div className="row-actions"><button className="button tiny secondary" onClick={()=>decidePermission(r.id,'rejected')}>Decline</button><button className="button tiny primary" onClick={()=>decidePermission(r.id,'approved')}>Approve</button></div>}</div>)}</div>
    {showPermissionForm && <div className="employee-modal-backdrop" onClick={()=>setShowPermissionForm(false)}><form className="employee-modal" onSubmit={submitPermission} onClick={e=>e.stopPropagation()}>
      <div className="employee-modal-head"><div><h2>New permission request</h2><p>Tell your manager when you need time away.</p></div><button type="button" onClick={()=>setShowPermissionForm(false)}><X size={18}/></button></div>
      <label>Request type<select value={permissionForm.request_type} onChange={e=>setPermissionForm({...permissionForm,request_type:e.target.value})}><option value="late_arrival">Late arrival</option><option value="early_departure">Early departure</option><option value="short_absence">Short absence</option></select></label>
      <label>Date<input type="date" required value={permissionForm.request_date} onChange={e=>setPermissionForm({...permissionForm,request_date:e.target.value})}/></label>
      <div className="employee-modal-grid"><label>From<input type="time" value={permissionForm.start_time} onChange={e=>setPermissionForm({...permissionForm,start_time:e.target.value})}/></label><label>To<input type="time" value={permissionForm.end_time} onChange={e=>setPermissionForm({...permissionForm,end_time:e.target.value})}/></label></div>
      <label>Reason<textarea required minLength={3} maxLength={2000} rows={3} value={permissionForm.reason} onChange={e=>setPermissionForm({...permissionForm,reason:e.target.value})}/></label>
      <div className="employee-modal-actions"><button type="button" className="button secondary" onClick={()=>setShowPermissionForm(false)}>Cancel</button><button className="button primary" disabled={permissionSaving}>{permissionSaving?'Submitting…':'Submit request'} <ArrowRight size={15}/></button></div>
    </form></div>}</div>;
  const genericPage = <div className="page-content"><SectionTitle title={active} subtitle={active==='Settings'?'Manage your workspace preferences and company settings.':`Keep your ${active.toLowerCase()} organized in one place.`} action={<button className="button primary" onClick={()=>notify(`Create ${active.toLowerCase()} flow opened`)}><Plus size={16}/> Create new</button>}/><div className="panel placeholder-panel"><div className="placeholder-icon"><Command size={24}/></div><h3>{active} workspace</h3><p>This section is part of the product plan. Its detailed workflows will be connected to the API as the modules are implemented.</p><button className="button secondary" onClick={()=>notify('You are viewing the UI preview')}>Explore workspace <ArrowRight size={15}/></button></div></div>;

  const page = active==='Overview'?overview:active==='People'?peoplePage:active==='Attendance'?attendancePage:active==='Time off'?timeOffPage:active==='Permissions'?permissionsPage:active==='Wellness'?wellnessPage:active==='Recognition'?recognitionPage:active==='Reports'?reportsPage:genericPage;

  if (authLoading) return <div className="auth-loading">Loading your workspace…</div>;
  if (!currentUser) return <LoginScreen onLogin={handleLogin}/>;
  return <div className="app-shell">{sidebar}{mobileOpen&&<button className="scrim" onClick={()=>setMobileOpen(false)} aria-label="Close menu"/>}<main className="main-area">{header}{page}</main>
    {showEmployeeForm && <div className="employee-modal-backdrop" onClick={()=>setShowEmployeeForm(false)}><form className="employee-modal" onSubmit={saveEmployee} onClick={e=>e.stopPropagation()}>
      <div className="employee-modal-head"><div><h2>Add employee</h2><p>Create a secure workspace account.</p></div><button type="button" onClick={()=>setShowEmployeeForm(false)} aria-label="Close"><X size={18}/></button></div>
      <label>Full name<input required minLength={2} maxLength={160} value={employeeForm.full_name} onChange={e=>setEmployeeForm({...employeeForm,full_name:e.target.value})}/></label>
      <label>Work email<input required type="email" value={employeeForm.email} onChange={e=>setEmployeeForm({...employeeForm,email:e.target.value})}/></label>
      <label>Temporary password<input required type="password" minLength={12} value={employeeForm.temporary_password} onChange={e=>setEmployeeForm({...employeeForm,temporary_password:e.target.value})} placeholder="At least 12 characters"/></label>
      <div className="employee-modal-grid"><label>Role<select value={employeeForm.role} onChange={e=>setEmployeeForm({...employeeForm,role:e.target.value})}><option value="employee">Employee</option><option value="manager">Manager</option><option value="hr">HR</option></select></label><label>Department<input value={employeeForm.department} onChange={e=>setEmployeeForm({...employeeForm,department:e.target.value})}/></label></div>
      <label>Designation<input value={employeeForm.designation} onChange={e=>setEmployeeForm({...employeeForm,designation:e.target.value})}/></label>
      <label>Manager<select value={employeeForm.manager_id} onChange={e=>setEmployeeForm({...employeeForm,manager_id:e.target.value})}><option value="">No manager assigned</option>{employees.filter(person=>person.role==="manager").map(person=><option key={person.id} value={person.id}>{person.full_name}</option>)}</select></label>

      <div className="employee-modal-actions"><button type="button" className="button secondary" onClick={()=>setShowEmployeeForm(false)}>Cancel</button><button className="button primary" disabled={employeeSaving}>{employeeSaving?"Saving…":"Add employee"} <ArrowRight size={15}/></button></div>
    </form></div>}
    {toast&&<div className="toast"><CircleCheck size={17}/>{toast}</div>}</div>;
}
