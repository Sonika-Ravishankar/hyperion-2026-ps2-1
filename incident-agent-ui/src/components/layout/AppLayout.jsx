import { useState } from 'react'
import { NavLink, Outlet, Link } from 'react-router-dom'
import { LayoutDashboard, FilePlus2, History, Menu, X, ShieldCheck } from 'lucide-react'
import { USE_MOCK } from '../../utils/constants'

const NAV = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/incidents/new', label: 'Report incident', icon: FilePlus2 },
  { to: '/history', label: 'Incident history', icon: History },
]

function Brand() {
  return (
    <Link to="/" className="flex items-center gap-2 text-white">
      <ShieldCheck className="size-6 text-gate" />
      <span className="text-lg font-semibold">Triage Desk</span>
    </Link>
  )
}

function NavList({ onNavigate }) {
  return (
    <nav className="mt-6 space-y-1">
      {NAV.map(({ to, label, icon: Icon, end }) => (
        <NavLink
          key={to}
          to={to}
          end={end}
          onClick={onNavigate}
          className={({ isActive }) =>
            `flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors ${
              isActive ? 'bg-rail-2 text-white' : 'text-white/70 hover:bg-rail-2/60 hover:text-white'
            }`
          }
        >
          <Icon className="size-4" />
          {label}
        </NavLink>
      ))}
    </nav>
  )
}

function ModePill() {
  return (
    <div className="flex items-center gap-2 rounded-md bg-rail-2 px-3 py-2 text-xs text-white/80">
      <span className={`size-2 rounded-full ${USE_MOCK ? 'bg-gate' : 'bg-emerald-400'}`} />
      {USE_MOCK ? 'Using mock data' : 'Connected to backend'}
    </div>
  )
}

export default function AppLayout() {
  const [open, setOpen] = useState(false)
  return (
    <div className="min-h-screen lg:grid lg:grid-cols-[16rem_1fr]">
      <aside className="sticky top-0 hidden h-screen flex-col justify-between bg-rail p-5 lg:flex">
        <div>
          <Brand />
          <NavList />
        </div>
        <ModePill />
      </aside>

      <header className="flex items-center justify-between bg-rail px-4 py-3 lg:hidden">
        <Brand />
        <button aria-label={open ? 'Close menu' : 'Open menu'} className="rounded-md p-2 text-white" onClick={() => setOpen((o) => !o)}>
          {open ? <X className="size-5" /> : <Menu className="size-5" />}
        </button>
      </header>
      {open && (
        <div className="bg-rail px-4 pb-4 lg:hidden">
          <NavList onNavigate={() => setOpen(false)} />
          <div className="mt-4">
            <ModePill />
          </div>
        </div>
      )}

      <main className="min-w-0 px-4 py-6 sm:px-8 lg:py-8">
        <div className="mx-auto max-w-6xl">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
