import { useState } from "react";
import { Loader2 } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import { updateProfile } from "@/api/auth";
import { AvatarUpload } from "@/components/shared/AvatarUpload";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { toast } from "@/hooks/use-toast";

export function Profile() {
  const { state, refreshUser } = useAuth();
  const user = state.user;
  if (!user) return null;

  const [fullName, setFullName] = useState(user.full_name);
  const [email, setEmail] = useState(user.email);
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [avatarUrl, setAvatarUrl] = useState(user.avatar_url || "");
  const [saving, setSaving] = useState(false);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!currentPassword) {
      toast({ title: "Current password required", description: "Enter your current password to save changes.", variant: "destructive" });
      return;
    }

    const data: Parameters<typeof updateProfile>[0] = { current_password: currentPassword };
    if (fullName !== user.full_name) data.full_name = fullName;
    if (email !== user.email) data.email = email;
    if (newPassword) data.password = newPassword;

    if (Object.keys(data).length === 1) {
      toast({ title: "No changes", description: "Nothing to update." });
      return;
    }

    setSaving(true);
    try {
      await updateProfile(data);
      await refreshUser();
      toast({ title: "Profile updated!", variant: "success" });
      setCurrentPassword("");
      setNewPassword("");
    } catch (err: any) {
      const msg = err.response?.data?.detail || "Failed to update profile.";
      toast({ title: "Update failed", description: msg, variant: "destructive" });
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold text-primary mb-6">Profile</h1>

      <div className="mb-8">
        <AvatarUpload
          currentUrl={avatarUrl}
          userName={user.full_name}
          onAvatarChange={(url) => {
            setAvatarUrl(url);
            refreshUser();
          }}
        />
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Edit Details</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSave} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="pname">Full Name</Label>
              <Input id="pname" value={fullName} onChange={(e) => setFullName(e.target.value)} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="pemail">Email</Label>
              <Input id="pemail" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
            </div>
            <div className="border-t pt-4 space-y-4">
              <p className="text-sm font-medium text-foreground">Verify your identity to save changes</p>
              <div className="space-y-2">
                <Label htmlFor="pcurrent">Current Password</Label>
                <Input id="pcurrent" type="password" value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)} required />
              </div>
              <div className="space-y-2">
                <Label htmlFor="ppassword">New Password (leave blank to keep current)</Label>
                <Input id="ppassword" type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
              </div>
            </div>
            <Button type="submit" disabled={saving}>
              {saving ? <Loader2 className="h-4 w-4 animate-spin mr-2" /> : null}
              Save Changes
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
