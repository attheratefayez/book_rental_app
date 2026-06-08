import { useEffect, useState } from "react";
import { Loader2, Settings } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { getConfig, type SystemConfig } from "@/api/config";
import { toast } from "@/hooks/use-toast";

export function ConfigPage() {
  const [config, setConfig] = useState<SystemConfig | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    getConfig()
      .then(setConfig)
      .catch(() => toast({ title: "Failed to load config", variant: "destructive" }))
      .finally(() => setIsLoading(false));
  }, []);

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-primary">System Configuration</h1>
        <p className="text-muted-foreground">Read-only view of active system settings.</p>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-20">
          <Loader2 className="h-8 w-8 animate-spin text-primary" />
        </div>
      ) : config ? (
        <div className="grid sm:grid-cols-2 gap-4 max-w-2xl">
          <Card className="glass-card-dark border-0">
            <CardContent className="p-5">
              <div className="flex items-start gap-3">
                <Settings className="h-5 w-5 text-accent mt-0.5" />
                <div>
                  <p className="text-sm text-foreground/60">Overdue Fine Per Day</p>
                  <p className="text-xl font-bold mt-1">${config.overdue_fine_per_day.toFixed(2)}</p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card className="glass-card-dark border-0">
            <CardContent className="p-5">
              <div className="flex items-start gap-3">
                <Settings className="h-5 w-5 text-accent mt-0.5" />
                <div>
                  <p className="text-sm text-foreground/60">Suspension Threshold</p>
                  <p className="text-xl font-bold mt-1">{config.suspension_overdue_threshold} overdue books</p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card className="glass-card-dark border-0">
            <CardContent className="p-5">
              <div className="flex items-start gap-3">
                <Settings className="h-5 w-5 text-accent mt-0.5" />
                <div>
                  <p className="text-sm text-foreground/60">JWT Access Token Expiry</p>
                  <p className="text-xl font-bold mt-1">{config.jwt_access_expire_minutes} minutes</p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card className="glass-card-dark border-0">
            <CardContent className="p-5">
              <div className="flex items-start gap-3">
                <Settings className="h-5 w-5 text-accent mt-0.5" />
                <div>
                  <p className="text-sm text-foreground/60">JWT Refresh Token Expiry</p>
                  <p className="text-xl font-bold mt-1">{config.jwt_refresh_expire_days} days</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      ) : (
        <p className="text-muted-foreground">Failed to load configuration.</p>
      )}
    </div>
  );
}
