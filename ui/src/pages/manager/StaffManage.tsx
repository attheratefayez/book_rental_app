import { useEffect, useState } from "react";
import { Loader2, Trash2, UserPlus, Pencil, Shield } from "lucide-react";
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
  DialogTrigger,
} from "@/components/ui/dialog";
import { getStaffList, createStaff, updateStaff, deactivateStaff } from "@/api/staff";
import { suspendUser, unsuspendUser } from "@/api/users";
import { toast } from "@/hooks/use-toast";
import type { StaffMember, CreateStaffRequest } from "@/types/staff";

export function StaffManage() {
  const [staff, setStaff] = useState<StaffMember[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [form, setForm] = useState<CreateStaffRequest & { confirm_password: string; manager_confirm: string }>({
    email: "",
    password: "",
    full_name: "",
    manager_password: "",
    confirm_password: "",
    manager_confirm: "",
  });
  const [isCreating, setIsCreating] = useState(false);
  const [editTarget, setEditTarget] = useState<StaffMember | null>(null);
  const [editForm, setEditForm] = useState({ full_name: "", email: "", password: "", is_verified: false });
  const [isSavingEdit, setIsSavingEdit] = useState(false);

  const fetchStaff = () => {
    setIsLoading(true);
    getStaffList()
      .then((list) => setStaff(list))
      .catch(() => toast({ title: "Failed to load staff", variant: "destructive" }))
      .finally(() => setIsLoading(false));
  };

  useEffect(() => { fetchStaff(); }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();

    if (form.password.length < 6) {
      toast({ title: "Validation failed", description: "Staff password must be at least 6 characters.", variant: "destructive" });
      return;
    }
    if (form.password !== form.confirm_password) {
      toast({ title: "Validation failed", description: "Staff passwords do not match.", variant: "destructive" });
      return;
    }
    if (form.manager_password.length < 6) {
      toast({ title: "Validation failed", description: "Please enter your manager password.", variant: "destructive" });
      return;
    }
    if (form.manager_password !== form.manager_confirm) {
      toast({ title: "Validation failed", description: "Manager passwords do not match.", variant: "destructive" });
      return;
    }

    setIsCreating(true);
    try {
      await createStaff({
        email: form.email,
        password: form.password,
        full_name: form.full_name,
        manager_password: form.manager_password,
      });
      toast({ title: "Staff created!", variant: "success" });
      setDialogOpen(false);
      setForm({ email: "", password: "", full_name: "", manager_password: "", confirm_password: "", manager_confirm: "" });
      fetchStaff();
    } catch (err: any) {
      const msg = err.response?.data?.detail || "Failed to create staff.";
      toast({ title: "Failed to create", description: msg, variant: "destructive" });
    } finally {
      setIsCreating(false);
    }
  };

  const handleDelete = async (id: string, name: string) => {
    if (!confirm(`Deactivate ${name}? They can be reactivated later.`)) return;
    try {
      await deactivateStaff(id);
      toast({ title: "Staff deactivated", description: `${name} has been deactivated.` });
      fetchStaff();
    } catch {
      toast({ title: "Failed to delete", variant: "destructive" });
    }
  };

  const openEdit = (member: StaffMember) => {
    setEditTarget(member);
    setEditForm({ full_name: member.full_name, email: member.email, password: "", is_verified: member.is_verified });
  };

  const handleEditSave = async () => {
    if (!editTarget) return;
    setIsSavingEdit(true);
    try {
      const data: Record<string, unknown> = {};
      if (editForm.full_name !== editTarget.full_name) data.full_name = editForm.full_name;
      if (editForm.email !== editTarget.email) data.email = editForm.email;
      if (editForm.password) data.password = editForm.password;
      if (editForm.is_verified !== editTarget.is_verified) data.is_verified = editForm.is_verified;
      await updateStaff(editTarget.id, data);
      toast({ title: "Staff updated!", variant: "success" });
      setEditTarget(null);
      fetchStaff();
    } catch (err: any) {
      toast({ title: "Failed to update", description: err.response?.data?.detail || "Error", variant: "destructive" });
    } finally {
      setIsSavingEdit(false);
    }
  };

  const handleSuspend = async (member: StaffMember) => {
    const action = member.is_suspended ? "unsuspend" : "suspend";
    if (!confirm(`${action === "suspend" ? "Suspend" : "Unsuspend"} ${member.full_name}?`)) return;
    try {
      if (member.is_suspended) {
        await unsuspendUser(member.id);
        toast({ title: "Staff unsuspended", variant: "success" });
      } else {
        await suspendUser(member.id);
        toast({ title: "Staff suspended", variant: "success" });
      }
      fetchStaff();
    } catch {
      toast({ title: `Failed to ${action}`, variant: "destructive" });
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-primary">Staff Management</h1>
          <p className="text-muted-foreground">{staff.length} staff members</p>
        </div>
        <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
          <DialogTrigger asChild>
            <Button>
              <UserPlus className="h-4 w-4 mr-2" /> Add Staff
            </Button>
          </DialogTrigger>
          <DialogContent className="sm:max-w-md">
            <form onSubmit={handleCreate}>
              <DialogHeader>
                <DialogTitle>Create Staff Account</DialogTitle>
                <DialogDescription>Fill in the details for the new staff member.</DialogDescription>
              </DialogHeader>
              <div className="space-y-4 py-4">
                <div className="space-y-2">
                  <Label htmlFor="sfull_name">Staff Full Name</Label>
                  <Input id="sfull_name" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} required />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="semail">Staff Email</Label>
                  <Input id="semail" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-2">
                    <Label htmlFor="spassword">Staff Password</Label>
                    <Input id="spassword" type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="sconfirm">Confirm Password</Label>
                    <Input id="sconfirm" type="password" value={form.confirm_password} onChange={(e) => setForm({ ...form, confirm_password: e.target.value })} required />
                  </div>
                </div>

                <div className="border-t pt-4">
                  <p className="text-sm font-medium text-foreground mb-3">Verify your identity as manager</p>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-2">
                      <Label htmlFor="mpassword">Your Password</Label>
                      <Input id="mpassword" type="password" value={form.manager_password} onChange={(e) => setForm({ ...form, manager_password: e.target.value })} required />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="mconfirm">Confirm Password</Label>
                      <Input id="mconfirm" type="password" value={form.manager_confirm} onChange={(e) => setForm({ ...form, manager_confirm: e.target.value })} required />
                    </div>
                  </div>
                </div>
              </div>
              <DialogFooter>
                <Button type="submit" disabled={isCreating}>
                  {isCreating ? <Loader2 className="h-4 w-4 animate-spin" /> : "Create Staff"}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      <div className="rounded-lg border bg-card shadow-sm">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Name</TableHead>
              <TableHead>Email</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Suspended</TableHead>
              <TableHead>Created</TableHead>
              <TableHead className="w-28">Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading ? (
              <TableRow>
                <TableCell colSpan={6} className="text-center py-10">
                  <Loader2 className="h-6 w-6 animate-spin mx-auto text-primary" />
                </TableCell>
              </TableRow>
            ) : staff.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} className="text-center py-10 text-muted-foreground">
                  No staff members yet.
                </TableCell>
              </TableRow>
            ) : (
              staff.map((member) => (
                <TableRow key={member.id}>
                  <TableCell className="font-medium">{member.full_name}</TableCell>
                  <TableCell>{member.email}</TableCell>
                  <TableCell>
                    <Badge variant={member.is_verified ? "success" : "warning"} className="text-xs">
                      {member.is_verified ? "Active" : "Pending"}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    {member.is_suspended ? (
                      <Badge variant="destructive" className="text-xs">Suspended</Badge>
                    ) : (
                      <span className="text-muted-foreground text-sm">-</span>
                    )}
                  </TableCell>
                  <TableCell className="text-sm">{new Date(member.created_at).toLocaleDateString()}</TableCell>
                  <TableCell>
                    <div className="flex items-center gap-1">
                      <Button variant="ghost" size="icon" className="h-8 w-8" onClick={() => openEdit(member)} title="Edit">
                        <Pencil className="h-4 w-4" />
                      </Button>
                      <Button variant="ghost" size="icon" className="h-8 w-8" onClick={() => handleSuspend(member)}
                        title={member.is_suspended ? "Unsuspend" : "Suspend"}>
                        <Shield className="h-4 w-4" />
                      </Button>
                      <Button variant="ghost" size="icon" className="h-8 w-8 text-red-500" onClick={() => handleDelete(member.id, member.full_name)} title="Deactivate">
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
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
            <DialogTitle>Edit Staff</DialogTitle>
            <DialogDescription>Update details for {editTarget?.full_name}</DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="se_name">Full Name</Label>
              <Input id="se_name" value={editForm.full_name} onChange={(e) => setEditForm({ ...editForm, full_name: e.target.value })} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="se_email">Email</Label>
              <Input id="se_email" type="email" value={editForm.email} onChange={(e) => setEditForm({ ...editForm, email: e.target.value })} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="se_password">New Password (leave blank to keep)</Label>
              <Input id="se_password" type="password" value={editForm.password} onChange={(e) => setEditForm({ ...editForm, password: e.target.value })} />
            </div>
            <div className="flex items-center gap-3">
              <Switch
                id="se_verified"
                checked={editForm.is_verified}
                onCheckedChange={(v: boolean) => setEditForm({ ...editForm, is_verified: v })}
              />
              <Label htmlFor="se_verified">Email Verified</Label>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setEditTarget(null)}>Cancel</Button>
            <Button onClick={handleEditSave} disabled={isSavingEdit}>
              {isSavingEdit ? <Loader2 className="h-4 w-4 animate-spin mr-2" /> : null}
              Save
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
