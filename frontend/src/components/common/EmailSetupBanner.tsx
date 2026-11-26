/**
 * "Email isn't set up" warning. Without Microsoft Graph settings, email digests wait in the queue (they are
 * never logged and called sent); this says so wherever digests are looked at, with a link to fix it.
 */
import { Link } from "react-router-dom"
import { MailWarning } from "lucide-react"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"
import { useEmailDeliveryStatus } from "@/api/hooks"
import { useSession } from "@/context/session"
import { can } from "@/lib/access"
import { cn } from "@/lib/utils"

export function EmailSetupBanner({ enabled = true, className }: { enabled?: boolean; className?: string }) {
  const { user } = useSession()
  enabled = enabled && can(user, "runs") // the status lives with the runs module (digests)
  const q = useEmailDeliveryStatus(enabled)
  const mode = q.data?.mode
  if (!enabled || !q.data || (mode !== "not_configured" && mode !== "disabled")) return null
  const n = q.data.waiting
  const waiting = n
    ? `${n.toLocaleString("en-IN")} email digest${n === 1 ? " is" : "s are"} waiting and will be sent once it is.`
    : "Email digests will wait until it is."
  return (
    <Alert className={cn("border-warning/40 bg-warning/10 animate-in fade-in-0 slide-in-from-top-1 duration-300", className)}>
      <MailWarning className="text-warning" />
      <AlertTitle>{mode === "disabled" ? "Email delivery is switched off" : "Email isn't set up"}</AlertTitle>
      <AlertDescription className="flex flex-wrap items-center gap-x-4 gap-y-2">
        <span>{waiting} Nothing is lost: digests stay queued, oldest first.</span>
        {can(user, "integrations", "manage") && (
          <Button asChild size="sm" variant="outline" className="h-7">
            <Link to="/integrations">{mode === "disabled" ? "Switch it on" : "Set up email"}</Link>
          </Button>
        )}
      </AlertDescription>
    </Alert>
  )
}
