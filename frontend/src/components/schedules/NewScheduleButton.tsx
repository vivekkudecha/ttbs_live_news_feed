import { Link } from "react-router-dom"
import { CalendarPlus } from "lucide-react"
import { Button } from "@/components/ui/button"
import { useSession } from "@/context/session"
import { can } from "@/lib/access"

/** The one way to start research: opens the New schedule wizard page. Hidden without runs:manage
 * (creating a schedule needs it; the server enforces it). */
export function NewScheduleButton({ label = "New schedule" }: { label?: string }) {
  const { user } = useSession()
  if (!can(user, "runs", "manage")) return null
  return (
    <Button variant="brand" asChild>
      <Link to="/schedules/new">
        <CalendarPlus /> {label}
      </Link>
    </Button>
  )
}
