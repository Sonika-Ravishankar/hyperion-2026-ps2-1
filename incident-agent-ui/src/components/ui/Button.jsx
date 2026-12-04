import { Loader2 } from 'lucide-react'

const VARIANTS = {
  primary: 'bg-brand text-white hover:bg-brand-dark',
  secondary: 'bg-card text-ink border border-line hover:bg-paper',
  danger: 'bg-crit text-white hover:bg-crit/90',
  gate: 'bg-gate text-ink hover:bg-gate/90',
  ghost: 'text-brand hover:bg-brand/10',
}

export default function Button({ variant = 'primary', loading = false, disabled, icon: Icon, className = '', children, ...rest }) {
  return (
    <button
      type="button"
      disabled={disabled || loading}
      className={`inline-flex items-center justify-center gap-2 rounded-md px-4 py-2 text-sm font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-60 ${VARIANTS[variant]} ${className}`}
      {...rest}
    >
      {loading ? <Loader2 className="size-4 animate-spin motion-reduce:animate-none" /> : Icon && <Icon className="size-4" />}
      {children}
    </button>
  )
}
