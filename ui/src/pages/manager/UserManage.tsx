import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Loader2, Pencil, Shield, History } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { listUsers, updateUser, suspendUser, unsuspendUser, updateUserRole, type ManageUser } from "@/api/users";
import { toast } from "@/hooks/use-toast";

export function UserManage() {
  const location = useLocation();
  const isAdmin = location.pathname.startsWith("/admin");
  const userRentalsBase = isAdmin ? "/admin/users" : "/manager/users";
  const [users, setUsers] = useState<ManageUser[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [editTarget, setEditTarget] = useState<ManageUser | null>(null);
  const [editForm, setEditForm] = useState({ full_name: "", email: "", password: "", is_verified: false });
  const [saving, setSaving] = useState(false);

  const fetchUsers = () => {
    setIsLoading(true);
    listUsers()
      .then(setUsers)
      .catch(() => toast({ title: "Failed to load users", variant: "destructive" }))
      .finally(() => setIsLoading(false));
  };

  useEffect(() => { fetchUsers(); }, []);

  const openEdit = (u: ManageUser) => {
    setEditTarget(u);
    setEditForm({ full_name: u.full_name, email: u.email, password: "", is_verified: u.is_verified });
  };

  const handleEditSave = async () => {
    if (!editTarget) return;
    setSaving(true);
    try {
      const data: Record<string, unknown> = {};
      if (editForm.full_name !== editTarget.full_name) data.full_name = editForm.full_name;
      if (editForm.email !== editTarget.email) data.email = editForm.email;
      if (editForm.password) data.password = editForm.password;
      if (editForm.is_verified !== editTarget.is_verified) data.is_verified = editForm.is_verified;
      await updateUser(editTarget.id, data);
      toast({ title: "User updated!", variant: "success" });
      setEditTarget(null);
      fetchUsers();
    } catch (err: any) {
      toast({ title: "Failed to update", description: err.response?.data?.detail || "Error", variant: "destructive" });
    } finally {
      setSaving(false);
    }
  };

  const handleSuspend = async (u: ManageUser) => {
    const action = u.is_suspended ? "unsuspend" : "suspend";
    if (!confirm(`${action === "suspend" ? "Suspend" : "Unsuspend"} ${u.full_name}?`)) return;
    try {
      if (u.is_suspended) {
        await unsuspendUser(u.id);
        toast({ title: "User unsuspended", variant: "success" });
      } else {
        await suspendUser(u.id);
        toast({ title: "User suspended", variant: "success" });
      }
      fetchUsers();
    } catch {
      toast({ title: `Failed to ${action} user`, variant: "destructive" });
    }
  };

  const handleRoleChange = async (u: ManageUser, role: string) => {
    if (!confirm(`Change ${u.full_name}'s role to "${role}"?`)) return;
    try {
      await updateUserRole(u.id, role);
      toast({ title: "Role updated!", variant: "success" });
      fetchUsers();
    } catch (err: any) {
      toast({ title: "Failed to update role", description: err.response?.data?.detail || "Error", variant: "destructive" });
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-primary">User Management</h1>
          <p className="text-muted-foreground">{users.length} registered users</p>
        </div>
      </div>

      <div className="rounded-lg border bg-card shadow-sm">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Name</TableHead>
              <TableHead>Email</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Suspended</TableHead>
              <TableHead>Role</TableHead>
              <TableHead>Joined</TableHead>
              <TableHead className="w-28">Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading ? (
              <TableRow>
                <TableCell colSpan={7} className="text-center py-10">
                  <Loader2 className="h-6 w-6 animate-spin mx-auto text-primary" />
                </TableCell>
              </TableRow>
            ) : users.length === 0 ? (
              <TableRow>
                <TableCell colSpan={7} className="text-center py-10 text-muted-foreground">
                  No users yet.
                </TableCell>
              </TableRow>
            ) : (
              users.map((u) => (
                <TableRow key={u.id}>
                  <TableCell className="font-medium">{u.full_name}</TableCell>
                  <TableCell>{u.email}</TableCell>
                  <TableCell>
                    <Badge variant={u.is_verified ? "success" : "warning"} className="text-xs">
                      {u.is_verified ? "Verified" : "Pending"}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    {u.is_suspended ? (
                      <Badge variant="destructive" className="text-xs">Suspended</Badge>
                    ) : (
                      <span className="text-muted-foreground text-sm">-</span>
                    )}
                  </TableCell>
                  <TableCell>
                    <Badge variant="outline" className="text-xs capitalize">{u.role}</Badge>
                  </TableCell>
                  <TableCell className="text-sm">{new Date(u.created_at).toLocaleDateString()}</TableCell>
                  <TableCell>
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="ghost" size="icon" className="h-8 w-8">
                          <Pencil className="h-4 w-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        <DropdownMenuItem onClick={() => openEdit(u)}>
                          <Pencil className="h-4 w-4 mr-2" /> Edit
                        </DropdownMenuItem>
                        <DropdownMenuItem onClick={() => handleSuspend(u)}>
                          <Shield className="h-4 w-4 mr-2" />
                          {u.is_suspended ? "Unsuspend" : "Suspend"}
                        </DropdownMenuItem>
                        <DropdownMenuItem onClick={() => handleRoleChange(u, "staff")}>
                          Promote to Staff
                        </DropdownMenuItem>
                        <DropdownMenuItem onClick={() => handleRoleChange(u, "manager")}>
                          Promote to Manager
                        </DropdownMenuItem>
                        <DropdownMenuItem asChild>
                          <Link to={`${userRentalsBase}/${u.id}/rentals`} className="flex items-center">
                            <History className="h-4 w-4 mr-2" /> View Rentals
                          </Link>
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </div>

      <Dialog open={!!editTarget} onOpenChange={(o) => { if (!o) setEditTarget(null); }}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Edit User</DialogTitle>
            <DialogDescription>Update details for {editTarget?.full_name}</DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="ue_name">Full Name</Label>
              <Input id="ue_name" value={editForm.full_name} onChange={(e) => setEditForm({ ...editForm, full_name: e.target.value })} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="ue_email">Email</Label>
              <Input id="ue_email" type="email" value={editForm.email} onChange={(e) => setEditForm({ ...editForm, email: e.target.value })} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="ue_password">New Password (leave blank to keep)</Label>
              <Input id="ue_password" type="password" value={editForm.password} onChange={(e) => setEditForm({ ...editForm, password: e.target.value })} />
            </div>
            <div className="flex items-center gap-3">
              <Switch
                id="ue_verified"
                checked={editForm.is_verified}
                onCheckedChange={(v) => setEditForm({ ...editForm, is_verified: v })}
              />
              <Label htmlFor="ue_verified">Email Verified</Label>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setEditTarget(null)}>Cancel</Button>
            <Button onClick={handleEditSave} disabled={saving}>
              {saving ? <Loader2 className="h-4 w-4 animate-spin mr-2" /> : null}
              Save
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
