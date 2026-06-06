import { useState } from "react";
import {
  Activity,
  Users,
  BookOpen,
  ScrollText,
  Server,
  Database,
  Clock,
  AlertCircle,
  CheckCircle,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

interface Stat {
  label: string;
  value: string | number;
  icon: React.ElementType;
  change?: string;
  changeType?: "up" | "down" | "neutral";
}

interface ServiceStatus {
  name: string;
  status: "operational" | "degraded" | "down";
  latency: string;
}

export function AdminDashboard() {
  const [stats] = useState<Stat[]>([
    { label: "Total Users", value: "1,284", icon: Users, change: "+12%", changeType: "up" },
    { label: "Books", value: "3,421", icon: BookOpen, change: "+8", changeType: "up" },
    { label: "Active Rentals", value: "247", icon: ScrollText, change: "-3%", changeType: "down" },
    { label: "System Uptime", value: "99.97%", icon: Activity, change: "30d", changeType: "neutral" },
  ]);

  const [services] = useState<ServiceStatus[]>([
    { name: "Auth Service", status: "operational", latency: "12ms" },
    { name: "Book Service", status: "operational", latency: "8ms" },
    { name: "Rental Service", status: "operational", latency: "15ms" },
    { name: "Notification Service", status: "operational", latency: "23ms" },
    { name: "Redis", status: "operational", latency: "1ms" },
    { name: "Database (SQLite)", status: "operational", latency: "3ms" },
  ]);

  const recentEvents = [
    { time: "2 min ago", event: "Rental created", detail: "User #1023 rented 'Dune'" },
    { time: "15 min ago", event: "Book returned", detail: "Staff processed return for '1984'" },
    { time: "1 hour ago", event: "New user registered", detail: "user@example.com signed up" },
    { time: "3 hours ago", event: "Staff created", detail: "Manager added new staff member" },
  ];

  return (
    <div className="text-foreground">
      <div className="mb-8">
        <h1 className="text-2xl font-bold">Admin Overview</h1>
        <p className="text-foreground/60 mt-1">System-wide monitoring and configuration panel.</p>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <Card key={stat.label} className="glass-card-dark border-0">
              <CardContent className="p-5">
                <div className="flex items-start justify-between">
                  <div>
                    <p className="text-sm text-foreground/60">{stat.label}</p>
                    <p className="text-2xl font-bold mt-1">{stat.value}</p>
                  </div>
                  <div className="rounded-xl bg-accent/20 p-3">
                    <Icon className="h-5 w-5 text-accent" />
                  </div>
                </div>
                {stat.change && (
                  <div className="mt-3 flex items-center gap-1">
                    <span
                      className={`text-xs font-medium ${
                        stat.changeType === "up"
                          ? "text-emerald-400"
                          : stat.changeType === "down"
                            ? "text-red-400"
                            : "text-foreground/40"
                      }`}
                    >
                      {stat.change}
                    </span>
                    <span className="text-xs text-foreground/40">vs last period</span>
                  </div>
                )}
              </CardContent>
            </Card>
          );
        })}
      </div>

      <div className="grid lg:grid-cols-2 gap-6 mb-8">
        <Card className="glass-card-dark border-0">
          <CardHeader>
            <CardTitle className="text-foreground flex items-center gap-2 text-lg">
              <Server className="h-5 w-5 text-accent" /> Service Status
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {services.map((svc) => (
                <div key={svc.name} className="flex items-center justify-between py-2.5 border-b border-white/5 last:border-0">
                  <div className="flex items-center gap-3">
                    {svc.status === "operational" ? (
                      <CheckCircle className="h-4 w-4 text-emerald-400" />
                    ) : svc.status === "degraded" ? (
                      <AlertCircle className="h-4 w-4 text-amber-400" />
                    ) : (
                      <AlertCircle className="h-4 w-4 text-red-400" />
                    )}
                    <span className="text-sm font-medium text-foreground/90">{svc.name}</span>
                  </div>
                  <div className="flex items-center gap-3 text-xs">
                    <span className="text-foreground/40">{svc.latency}</span>
                    <Badge
                      variant={svc.status === "operational" ? "success" : "destructive"}
                      className="text-[10px] px-2 py-0"
                    >
                      {svc.status}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card className="glass-card-dark border-0">
          <CardHeader>
            <CardTitle className="text-foreground flex items-center gap-2 text-lg">
              <Clock className="h-5 w-5 text-accent" /> Recent Events
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {recentEvents.map((evt, i) => (
                <div key={i} className="flex gap-3 pb-4 border-b border-white/5 last:border-0 last:pb-0">
                  <div className="h-2 w-2 rounded-full bg-accent mt-2 shrink-0" />
                  <div>
                    <p className="text-sm font-medium text-foreground/90">{evt.event}</p>
                    <p className="text-xs text-foreground/50 mt-0.5">{evt.detail}</p>
                    <p className="text-[10px] text-foreground/30 mt-1">{evt.time}</p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid lg:grid-cols-3 gap-4">
        <Card className="glass-card-dark border-0">
          <CardContent className="p-5">
            <div className="flex items-center gap-3 mb-3">
              <Database className="h-5 w-5 text-accent" />
              <h3 className="text-sm font-semibold text-foreground">Database</h3>
            </div>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between text-foreground/60">
                <span>Connections</span><span className="text-foreground">4</span>
              </div>
              <div className="flex justify-between text-foreground/60">
                <span>Size</span><span className="text-foreground">2.3 MB</span>
              </div>
              <div className="flex justify-between text-foreground/60">
                <span>Queries/sec</span><span className="text-foreground">12</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="glass-card-dark border-0">
          <CardContent className="p-5">
            <div className="flex items-center gap-3 mb-3">
              <Users className="h-5 w-5 text-accent" />
              <h3 className="text-sm font-semibold text-foreground">User Stats</h3>
            </div>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between text-foreground/60">
                <span>Users</span><span className="text-foreground">1,284</span>
              </div>
              <div className="flex justify-between text-foreground/60">
                <span>Staff</span><span className="text-foreground">8</span>
              </div>
              <div className="flex justify-between text-foreground/60">
                <span>Managers</span><span className="text-foreground">2</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="glass-card-dark border-0">
          <CardContent className="p-5">
            <div className="flex items-center gap-3 mb-3">
              <Activity className="h-5 w-5 text-accent" />
              <h3 className="text-sm font-semibold text-foreground">Performance</h3>
            </div>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between text-foreground/60">
                <span>Avg Response</span><span className="text-foreground">45ms</span>
              </div>
              <div className="flex justify-between text-foreground/60">
                <span>P95 Latency</span><span className="text-foreground">120ms</span>
              </div>
              <div className="flex justify-between text-foreground/60">
                <span>Error Rate</span><span className="text-foreground">0.02%</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
